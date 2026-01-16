"""
OMOP Extractor Module
Extracts data from OMOP-CDM 5.4 database
"""

import pandas as pd
from sqlalchemy import create_engine, text
from typing import Dict, List, Optional
import logging


class OMOPExtractor:
    """Extracts data from OMOP Common Data Model database"""
    
    # Core OMOP tables needed for SDTM transformation
    CORE_TABLES = [
        'person',
        'observation_period',
        'visit_occurrence',
        'visit_detail',
        'condition_occurrence',
        'drug_exposure',
        'procedure_occurrence',
        'device_exposure',
        'measurement',
        'observation',
        'death',
        'specimen',
        'note'
    ]
    
    # Vocabulary tables
    VOCAB_TABLES = [
        'concept',
        'concept_ancestor',
        'concept_relationship',
        'vocabulary',
        'domain',
        'concept_class'
    ]
    
    # Domain to OMOP table mapping
    DOMAIN_MAPPING = {
        'DM': ['person', 'observation_period'],
        'SV': ['visit_occurrence', 'visit_detail'],
        'MH': ['condition_occurrence'],
        'CM': ['drug_exposure'],
        'EX': ['drug_exposure', 'device_exposure'],
        'PR': ['procedure_occurrence'],
        'LB': ['measurement', 'specimen'],
        'VS': ['measurement'],
        'EG': ['measurement'],
        'QS': ['observation'],
        'CE': ['observation'],
        'AE': ['condition_occurrence', 'observation'],
        'DS': ['death', 'observation_period'],
        'SE': ['observation_period']
    }
    
    def __init__(self, db_config: Dict):
        """
        Initialize OMOP extractor
        
        Args:
            db_config: Database configuration dictionary
        """
        self.logger = logging.getLogger(__name__)
        self.db_config = db_config
        self.engine = self._create_engine()
        self.schema = db_config.get('schema', 'public')
        
    def _create_engine(self):
        """Create database engine from config"""
        db_type = self.db_config['type']
        host = self.db_config['host']
        port = self.db_config['port']
        database = self.db_config['database']
        username = self.db_config['username']
        password = self.db_config['password']
        
        if db_type == 'postgresql':
            connection_string = f"postgresql://{username}:{password}@{host}:{port}/{database}"
        elif db_type == 'mssql':
            connection_string = f"mssql+pyodbc://{username}:{password}@{host}:{port}/{database}?driver=ODBC+Driver+17+for+SQL+Server"
        elif db_type == 'oracle':
            connection_string = f"oracle+cx_oracle://{username}:{password}@{host}:{port}/{database}"
        else:
            raise ValueError(f"Unsupported database type: {db_type}")
        
        return create_engine(connection_string)
    
    def extract_all(self, person_ids: Optional[List[int]] = None) -> Dict[str, pd.DataFrame]:
        """
        Extract all OMOP tables
        
        Args:
            person_ids: Optional list of person_ids to filter
            
        Returns:
            Dictionary of table_name -> DataFrame
        """
        self.logger.info("Extracting all OMOP tables")
        
        data = {}
        
        # Extract core tables
        for table in self.CORE_TABLES:
            try:
                data[table] = self.extract_table(table, person_ids)
                self.logger.info(f"Extracted {len(data[table])} rows from {table}")
            except Exception as e:
                self.logger.error(f"Failed to extract {table}: {str(e)}")
                data[table] = pd.DataFrame()
        
        # Extract vocabulary tables (no person filter)
        for table in self.VOCAB_TABLES:
            try:
                data[table] = self.extract_table(table, None)
                self.logger.info(f"Extracted {len(data[table])} rows from {table}")
            except Exception as e:
                self.logger.warning(f"Failed to extract vocabulary table {table}: {str(e)}")
        
        return data
    
    def extract_table(self, table_name: str, person_ids: Optional[List[int]] = None) -> pd.DataFrame:
        """
        Extract single OMOP table
        
        Args:
            table_name: Name of OMOP table
            person_ids: Optional list of person_ids to filter
            
        Returns:
            DataFrame with table data
        """
        query = f"SELECT * FROM {self.schema}.{table_name}"
        
        # Add person filter if applicable and provided
        if person_ids and table_name not in self.VOCAB_TABLES:
            if table_name == 'person':
                query += f" WHERE person_id IN ({','.join(map(str, person_ids))})"
            elif 'person_id' in self._get_table_columns(table_name):
                query += f" WHERE person_id IN ({','.join(map(str, person_ids))})"
        
        try:
            df = pd.read_sql(query, self.engine)
            return df
        except Exception as e:
            self.logger.error(f"Error extracting {table_name}: {str(e)}")
            raise
    
    def extract_for_domain(self, domain: str, person_ids: Optional[List[int]] = None) -> Dict[str, pd.DataFrame]:
        """
        Extract OMOP tables needed for specific SDTM domain
        
        Args:
            domain: SDTM domain code (e.g., 'DM', 'VS')
            person_ids: Optional list of person_ids to filter
            
        Returns:
            Dictionary of table_name -> DataFrame
        """
        if domain not in self.DOMAIN_MAPPING:
            raise ValueError(f"Unknown SDTM domain: {domain}")
        
        tables = self.DOMAIN_MAPPING[domain]
        self.logger.info(f"Extracting OMOP tables for domain {domain}: {tables}")
        
        data = {}
        for table in tables:
            data[table] = self.extract_table(table, person_ids)
        
        # Always include necessary vocabulary tables
        for vocab_table in ['concept', 'vocabulary']:
            data[vocab_table] = self.extract_table(vocab_table, None)
        
        return data
    
    def extract_demographics(self, person_ids: Optional[List[int]] = None) -> pd.DataFrame:
        """
        Extract demographics data with enriched information
        
        Args:
            person_ids: Optional list of person_ids to filter
            
        Returns:
            DataFrame with demographics
        """
        query = f"""
        SELECT 
            p.person_id,
            p.gender_concept_id,
            g.concept_name as gender,
            p.year_of_birth,
            p.month_of_birth,
            p.day_of_birth,
            p.birth_datetime,
            p.race_concept_id,
            r.concept_name as race,
            p.ethnicity_concept_id,
            e.concept_name as ethnicity,
            l.location_id,
            l.city,
            l.state,
            l.zip,
            l.county,
            l.country_concept_id,
            c.concept_name as country,
            op.observation_period_start_date,
            op.observation_period_end_date
        FROM {self.schema}.person p
        LEFT JOIN {self.schema}.concept g ON p.gender_concept_id = g.concept_id
        LEFT JOIN {self.schema}.concept r ON p.race_concept_id = r.concept_id
        LEFT JOIN {self.schema}.concept e ON p.ethnicity_concept_id = e.concept_id
        LEFT JOIN {self.schema}.location l ON p.location_id = l.location_id
        LEFT JOIN {self.schema}.concept c ON l.country_concept_id = c.concept_id
        LEFT JOIN (
            SELECT person_id, 
                   MIN(observation_period_start_date) as observation_period_start_date,
                   MAX(observation_period_end_date) as observation_period_end_date
            FROM {self.schema}.observation_period
            GROUP BY person_id
        ) op ON p.person_id = op.person_id
        """
        
        if person_ids:
            query += f" WHERE p.person_id IN ({','.join(map(str, person_ids))})"
        
        return pd.read_sql(query, self.engine)
    
    def extract_conditions(self, person_ids: Optional[List[int]] = None) -> pd.DataFrame:
        """
        Extract condition occurrences with concept information
        
        Args:
            person_ids: Optional list of person_ids to filter
            
        Returns:
            DataFrame with conditions
        """
        query = f"""
        SELECT 
            co.condition_occurrence_id,
            co.person_id,
            co.condition_concept_id,
            c.concept_name as condition_name,
            c.concept_code as condition_code,
            v.vocabulary_id as vocabulary,
            co.condition_start_date,
            co.condition_start_datetime,
            co.condition_end_date,
            co.condition_end_datetime,
            co.condition_type_concept_id,
            ct.concept_name as condition_type,
            co.condition_status_concept_id,
            cs.concept_name as condition_status,
            co.visit_occurrence_id,
            co.condition_source_value,
            co.condition_source_concept_id
        FROM {self.schema}.condition_occurrence co
        LEFT JOIN {self.schema}.concept c ON co.condition_concept_id = c.concept_id
        LEFT JOIN {self.schema}.vocabulary v ON c.vocabulary_id = v.vocabulary_id
        LEFT JOIN {self.schema}.concept ct ON co.condition_type_concept_id = ct.concept_id
        LEFT JOIN {self.schema}.concept cs ON co.condition_status_concept_id = cs.concept_id
        """
        
        if person_ids:
            query += f" WHERE co.person_id IN ({','.join(map(str, person_ids))})"
        
        query += " ORDER BY co.person_id, co.condition_start_date"
        
        return pd.read_sql(query, self.engine)
    
    def extract_measurements(self, person_ids: Optional[List[int]] = None, 
                           measurement_types: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Extract measurements with filtering options
        
        Args:
            person_ids: Optional list of person_ids to filter
            measurement_types: Optional list of measurement types (e.g., ['Laboratory', 'Vital Sign'])
            
        Returns:
            DataFrame with measurements
        """
        query = f"""
        SELECT 
            m.measurement_id,
            m.person_id,
            m.measurement_concept_id,
            c.concept_name as measurement_name,
            c.concept_code as measurement_code,
            v.vocabulary_id as vocabulary,
            d.domain_id,
            m.measurement_date,
            m.measurement_datetime,
            m.measurement_type_concept_id,
            mt.concept_name as measurement_type,
            m.operator_concept_id,
            op.concept_name as operator,
            m.value_as_number,
            m.value_as_concept_id,
            vc.concept_name as value_as_name,
            m.unit_concept_id,
            u.concept_name as unit,
            m.range_low,
            m.range_high,
            m.visit_occurrence_id,
            m.measurement_source_value,
            m.measurement_source_concept_id,
            m.unit_source_value,
            m.value_source_value
        FROM {self.schema}.measurement m
        LEFT JOIN {self.schema}.concept c ON m.measurement_concept_id = c.concept_id
        LEFT JOIN {self.schema}.vocabulary v ON c.vocabulary_id = v.vocabulary_id
        LEFT JOIN {self.schema}.domain d ON c.domain_id = d.domain_id
        LEFT JOIN {self.schema}.concept mt ON m.measurement_type_concept_id = mt.concept_id
        LEFT JOIN {self.schema}.concept op ON m.operator_concept_id = op.concept_id
        LEFT JOIN {self.schema}.concept vc ON m.value_as_concept_id = vc.concept_id
        LEFT JOIN {self.schema}.concept u ON m.unit_concept_id = u.concept_id
        WHERE 1=1
        """
        
        if person_ids:
            query += f" AND m.person_id IN ({','.join(map(str, person_ids))})"
        
        if measurement_types:
            types_str = ','.join([f"'{t}'" for t in measurement_types])
            query += f" AND mt.concept_name IN ({types_str})"
        
        query += " ORDER BY m.person_id, m.measurement_date, m.measurement_datetime"
        
        return pd.read_sql(query, self.engine)
    
    def extract_drug_exposures(self, person_ids: Optional[List[int]] = None) -> pd.DataFrame:
        """
        Extract drug exposures with enriched information
        
        Args:
            person_ids: Optional list of person_ids to filter
            
        Returns:
            DataFrame with drug exposures
        """
        query = f"""
        SELECT 
            de.drug_exposure_id,
            de.person_id,
            de.drug_concept_id,
            c.concept_name as drug_name,
            c.concept_code as drug_code,
            v.vocabulary_id as vocabulary,
            de.drug_exposure_start_date,
            de.drug_exposure_start_datetime,
            de.drug_exposure_end_date,
            de.drug_exposure_end_datetime,
            de.verbatim_end_date,
            de.drug_type_concept_id,
            dt.concept_name as drug_type,
            de.stop_reason,
            de.refills,
            de.quantity,
            de.days_supply,
            de.sig,
            de.route_concept_id,
            r.concept_name as route,
            de.lot_number,
            de.visit_occurrence_id,
            de.drug_source_value,
            de.drug_source_concept_id,
            de.route_source_value,
            de.dose_unit_source_value
        FROM {self.schema}.drug_exposure de
        LEFT JOIN {self.schema}.concept c ON de.drug_concept_id = c.concept_id
        LEFT JOIN {self.schema}.vocabulary v ON c.vocabulary_id = v.vocabulary_id
        LEFT JOIN {self.schema}.concept dt ON de.drug_type_concept_id = dt.concept_id
        LEFT JOIN {self.schema}.concept r ON de.route_concept_id = r.concept_id
        """
        
        if person_ids:
            query += f" WHERE de.person_id IN ({','.join(map(str, person_ids))})"
        
        query += " ORDER BY de.person_id, de.drug_exposure_start_date"
        
        return pd.read_sql(query, self.engine)
    
    def _get_table_columns(self, table_name: str) -> List[str]:
        """Get column names for a table"""
        query = f"""
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_schema = '{self.schema}' 
        AND table_name = '{table_name}'
        """
        
        try:
            df = pd.read_sql(query, self.engine)
            return df['column_name'].tolist()
        except:
            return []
    
    def get_concept_info(self, concept_ids: List[int]) -> pd.DataFrame:
        """
        Get detailed information for concept IDs
        
        Args:
            concept_ids: List of concept IDs
            
        Returns:
            DataFrame with concept information
        """
        if not concept_ids:
            return pd.DataFrame()
        
        query = f"""
        SELECT 
            c.concept_id,
            c.concept_name,
            c.domain_id,
            c.vocabulary_id,
            c.concept_class_id,
            c.standard_concept,
            c.concept_code,
            c.valid_start_date,
            c.valid_end_date,
            c.invalid_reason
        FROM {self.schema}.concept c
        WHERE c.concept_id IN ({','.join(map(str, concept_ids))})
        """
        
        return pd.read_sql(query, self.engine)
    
    def close(self):
        """Close database connection"""
        if self.engine:
            self.engine.dispose()
            self.logger.info("Database connection closed")
