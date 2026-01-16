"""
OMOP Oncology Extractor - Breast Cancer Specific
Extends base OMOP extractor with oncology extension support
"""

import pandas as pd
import logging
from typing import Dict, List, Optional
from datetime import datetime


class OMOPOncologyExtractor:
    """
    Specialized extractor for oncology data including breast cancer
    Requires OMOP CDM v5.4 with Oncology Extension
    """
    
    # Breast cancer specific concept IDs
    BREAST_CANCER_CONCEPTS = {
        'ductal_carcinoma': 4112853,
        'lobular_carcinoma': 4103357,
        'mixed_carcinoma': 4290270,
        'inflammatory_breast_cancer': 4145356,
        'dcis': 4145627,  # Ductal carcinoma in situ
        'lcis': 4265453,  # Lobular carcinoma in situ
        'triple_negative': 40481087,
        'her2_positive': 40481088
    }
    
    # Biomarker concept IDs
    BIOMARKER_CONCEPTS = {
        'ER': 40758570,   # Estrogen receptor
        'PR': 40758571,   # Progesterone receptor
        'HER2_IHC': 36304419,  # HER2 IHC
        'HER2_FISH': 36304420,  # HER2 FISH
        'Ki67': 36305249,
        'BRCA1': 36031453,
        'BRCA2': 36031454,
        'OncotypeDX': 36305250,
        'MammaPrint': 36305251
    }
    
    # Staging concepts
    STAGING_CONCEPTS = {
        'T_stage': 36769243,
        'N_stage': 36768594,
        'M_stage': 36769301,
        'overall_stage': 1635601
    }
    
    def __init__(self, db_config: Dict):
        """
        Initialize oncology extractor
        
        Args:
            db_config: Database configuration with oncology extension
        """
        self.logger = logging.getLogger(__name__)
        self.db_config = db_config
        self.schema = db_config.get('schema', 'public')
        
        # Initialize base extractor
        from extractors.omop_extractor import OMOPExtractor
        self.base_extractor = OMOPExtractor(db_config)
        self.engine = self.base_extractor.engine
        
        # Check if oncology extension exists
        self._verify_oncology_extension()
    
    def _verify_oncology_extension(self):
        """Verify that oncology extension tables exist"""
        query = f"""
        SELECT table_name 
        FROM information_schema.tables 
        WHERE table_schema = '{self.schema}' 
        AND table_name IN ('episode', 'episode_event')
        """
        
        tables = pd.read_sql(query, self.engine)
        
        if len(tables) < 2:
            self.logger.warning(
                "Oncology extension tables not found. "
                "Some features may not be available."
            )
    
    def extract_breast_cancer_cohort(self, 
                                    person_ids: Optional[List[int]] = None,
                                    include_biomarkers: bool = True,
                                    include_staging: bool = True,
                                    include_episodes: bool = True) -> Dict[str, pd.DataFrame]:
        """
        Extract complete breast cancer cohort with all relevant data
        
        Args:
            person_ids: Optional list of person_ids to filter
            include_biomarkers: Include biomarker measurements
            include_staging: Include staging information
            include_episodes: Include episode data
            
        Returns:
            Dictionary of DataFrames with all breast cancer data
        """
        self.logger.info("Extracting breast cancer cohort")
        
        # 1. Identify breast cancer patients if person_ids not provided
        if person_ids is None:
            person_ids = self._identify_breast_cancer_patients()
            self.logger.info(f"Identified {len(person_ids)} breast cancer patients")
        
        # 2. Extract base OMOP tables
        omop_data = self.base_extractor.extract_all(person_ids)
        
        # 3. Extract oncology-specific data
        if include_biomarkers:
            omop_data['biomarkers'] = self.extract_biomarkers(person_ids)
            self.logger.info(f"Extracted {len(omop_data['biomarkers'])} biomarker measurements")
        
        if include_staging:
            omop_data['staging'] = self.extract_staging(person_ids)
            self.logger.info(f"Extracted {len(omop_data['staging'])} staging records")
        
        if include_episodes:
            omop_data['episode'] = self.extract_episodes(person_ids)
            omop_data['episode_event'] = self.extract_episode_events(
                omop_data['episode']['episode_id'].tolist() if not omop_data['episode'].empty else []
            )
            self.logger.info(f"Extracted {len(omop_data['episode'])} episodes")
        
        # 4. Extract treatments
        omop_data['breast_cancer_regimens'] = self.identify_breast_cancer_regimens(person_ids)
        
        return omop_data
    
    def _identify_breast_cancer_patients(self) -> List[int]:
        """
        Identify all patients with breast cancer diagnosis
        
        Returns:
            List of person_ids with breast cancer
        """
        breast_cancer_concepts = list(self.BREAST_CANCER_CONCEPTS.values())
        
        query = f"""
        SELECT DISTINCT person_id
        FROM {self.schema}.condition_occurrence
        WHERE condition_concept_id IN ({','.join(map(str, breast_cancer_concepts))})
        """
        
        result = pd.read_sql(query, self.engine)
        return result['person_id'].tolist()
    
    def extract_biomarkers(self, person_ids: List[int]) -> pd.DataFrame:
        """
        Extract breast cancer biomarkers (ER, PR, HER2, Ki-67, etc.)
        
        Args:
            person_ids: List of person_ids
            
        Returns:
            DataFrame with biomarker measurements
        """
        biomarker_concepts = list(self.BIOMARKER_CONCEPTS.values())
        
        query = f"""
        SELECT 
            m.measurement_id,
            m.person_id,
            m.measurement_concept_id,
            c.concept_name as biomarker_name,
            c.concept_code as biomarker_code,
            m.measurement_date,
            m.measurement_datetime,
            m.measurement_type_concept_id,
            mt.concept_name as measurement_type,
            m.value_as_number,
            m.value_as_concept_id,
            vc.concept_name as value_name,
            m.unit_concept_id,
            u.concept_name as unit_name,
            m.range_low,
            m.range_high,
            m.modifier_concept_id,
            mc.concept_name as modifier_name,
            m.measurement_source_value,
            m.value_source_value
        FROM {self.schema}.measurement m
        JOIN {self.schema}.concept c ON m.measurement_concept_id = c.concept_id
        LEFT JOIN {self.schema}.concept mt ON m.measurement_type_concept_id = mt.concept_id
        LEFT JOIN {self.schema}.concept vc ON m.value_as_concept_id = vc.concept_id
        LEFT JOIN {self.schema}.concept u ON m.unit_concept_id = u.concept_id
        LEFT JOIN {self.schema}.concept mc ON m.modifier_concept_id = mc.concept_id
        WHERE m.person_id IN ({','.join(map(str, person_ids))})
        AND m.measurement_concept_id IN ({','.join(map(str, biomarker_concepts))})
        ORDER BY m.person_id, m.measurement_date
        """
        
        return pd.read_sql(query, self.engine)
    
    def extract_staging(self, person_ids: List[int]) -> pd.DataFrame:
        """
        Extract TNM staging information
        
        Args:
            person_ids: List of person_ids
            
        Returns:
            DataFrame with staging information
        """
        staging_concepts = list(self.STAGING_CONCEPTS.values())
        
        query = f"""
        SELECT 
            m.measurement_id,
            m.person_id,
            m.measurement_concept_id,
            c.concept_name as stage_component,
            m.measurement_date,
            m.value_as_concept_id,
            vc.concept_name as stage_value,
            m.modifier_concept_id,
            mc.concept_name as modifier_name,
            m.measurement_source_value
        FROM {self.schema}.measurement m
        JOIN {self.schema}.concept c ON m.measurement_concept_id = c.concept_id
        LEFT JOIN {self.schema}.concept vc ON m.value_as_concept_id = vc.concept_id
        LEFT JOIN {self.schema}.concept mc ON m.modifier_concept_id = mc.concept_id
        WHERE m.person_id IN ({','.join(map(str, person_ids))})
        AND m.measurement_concept_id IN ({','.join(map(str, staging_concepts))})
        ORDER BY m.person_id, m.measurement_date
        """
        
        return pd.read_sql(query, self.engine)
    
    def extract_episodes(self, person_ids: List[int]) -> pd.DataFrame:
        """
        Extract episode data (disease and treatment episodes)
        
        Args:
            person_ids: List of person_ids
            
        Returns:
            DataFrame with episodes
        """
        query = f"""
        SELECT 
            e.episode_id,
            e.person_id,
            e.episode_concept_id,
            ec.concept_name as episode_type,
            e.episode_start_date,
            e.episode_start_datetime,
            e.episode_end_date,
            e.episode_end_datetime,
            e.episode_parent_id,
            e.episode_number,
            e.episode_object_concept_id,
            eoc.concept_name as episode_object_name,
            e.episode_type_concept_id,
            etc.concept_name as episode_type_name,
            e.episode_source_value
        FROM {self.schema}.episode e
        JOIN {self.schema}.concept ec ON e.episode_concept_id = ec.concept_id
        LEFT JOIN {self.schema}.concept eoc ON e.episode_object_concept_id = eoc.concept_id
        LEFT JOIN {self.schema}.concept etc ON e.episode_type_concept_id = etc.concept_id
        WHERE e.person_id IN ({','.join(map(str, person_ids))})
        ORDER BY e.person_id, e.episode_start_date
        """
        
        return pd.read_sql(query, self.engine)
    
    def extract_episode_events(self, episode_ids: List[int]) -> pd.DataFrame:
        """
        Extract episode_event links
        
        Args:
            episode_ids: List of episode_ids
            
        Returns:
            DataFrame with episode-event relationships
        """
        if not episode_ids:
            return pd.DataFrame()
        
        query = f"""
        SELECT 
            ee.episode_id,
            ee.event_id,
            ee.episode_event_field_concept_id,
            c.concept_name as event_field_name
        FROM {self.schema}.episode_event ee
        JOIN {self.schema}.concept c ON ee.episode_event_field_concept_id = c.concept_id
        WHERE ee.episode_id IN ({','.join(map(str, episode_ids))})
        """
        
        return pd.read_sql(query, self.engine)
    
    def identify_breast_cancer_regimens(self, person_ids: List[int]) -> pd.DataFrame:
        """
        Identify chemotherapy regimens for breast cancer
        
        Args:
            person_ids: List of person_ids
            
        Returns:
            DataFrame with identified regimens
        """
        # Common breast cancer chemotherapy drugs
        drug_mapping = {
            'Doxorubicin': 1703653,
            'Cyclophosphamide': 1728416,
            'Docetaxel': 1714277,
            'Paclitaxel': 1719091,
            'Carboplatin': 1713332,
            'Trastuzumab': 1396833,
            'Pertuzumab': 40167785,
            'Fluorouracil': 1727544,
            'Epirubicin': 1703651,
            'Capecitabine': 1735188,
            'Eribulin': 40229555,
            'Tamoxifen': 1423293,
            'Letrozole': 1546242,
            'Anastrozole': 1501309,
            'Palbociclib': 45775876
        }
        
        drug_concepts = list(drug_mapping.values())
        
        query = f"""
        SELECT 
            de.drug_exposure_id,
            de.person_id,
            de.drug_concept_id,
            c.concept_name as drug_name,
            de.drug_exposure_start_date,
            de.drug_exposure_end_date,
            de.quantity,
            de.dose_unit_concept_id,
            du.concept_name as dose_unit,
            de.route_concept_id,
            r.concept_name as route,
            de.drug_source_value
        FROM {self.schema}.drug_exposure de
        JOIN {self.schema}.concept c ON de.drug_concept_id = c.concept_id
        LEFT JOIN {self.schema}.concept du ON de.dose_unit_concept_id = du.concept_id
        LEFT JOIN {self.schema}.concept r ON de.route_concept_id = r.concept_id
        WHERE de.person_id IN ({','.join(map(str, person_ids))})
        AND de.drug_concept_id IN ({','.join(map(str, drug_concepts))})
        ORDER BY de.person_id, de.drug_exposure_start_date
        """
        
        drug_exposures = pd.read_sql(query, self.engine)
        
        # Identify regimen patterns
        regimens = self._identify_regimen_patterns(drug_exposures)
        
        return regimens
    
    def _identify_regimen_patterns(self, drug_exposures: pd.DataFrame) -> pd.DataFrame:
        """
        Identify common breast cancer regimen patterns
        
        Common regimens:
        - AC: Doxorubicin + Cyclophosphamide
        - TCH: Docetaxel + Carboplatin + Trastuzumab
        - FEC: 5-FU + Epirubicin + Cyclophosphamide
        - Paclitaxel + Trastuzumab
        """
        regimens = []
        
        for person_id in drug_exposures['person_id'].unique():
            person_drugs = drug_exposures[
                drug_exposures['person_id'] == person_id
            ].sort_values('drug_exposure_start_date')
            
            # Look for AC pattern (Doxorubicin + Cyclophosphamide within 3 days)
            ac_regimens = self._find_AC_pattern(person_drugs)
            regimens.extend(ac_regimens)
            
            # Look for TCH pattern
            tch_regimens = self._find_TCH_pattern(person_drugs)
            regimens.extend(tch_regimens)
            
            # Look for paclitaxel monotherapy or combination
            pac_regimens = self._find_paclitaxel_pattern(person_drugs)
            regimens.extend(pac_regimens)
        
        return pd.DataFrame(regimens)
    
    def _find_AC_pattern(self, person_drugs: pd.DataFrame) -> List[Dict]:
        """Find AC (Doxorubicin + Cyclophosphamide) pattern"""
        ac_regimens = []
        
        doxorubicin = person_drugs[person_drugs['drug_concept_id'] == 1703653]
        cyclophosphamide = person_drugs[person_drugs['drug_concept_id'] == 1728416]
        
        for _, dox in doxorubicin.iterrows():
            dox_date = pd.to_datetime(dox['drug_exposure_start_date'])
            
            # Find cyclophosphamide within 3 days
            cyclo_match = cyclophosphamide[
                (pd.to_datetime(cyclophosphamide['drug_exposure_start_date']) >= dox_date - pd.Timedelta(days=3)) &
                (pd.to_datetime(cyclophosphamide['drug_exposure_start_date']) <= dox_date + pd.Timedelta(days=3))
            ]
            
            if not cyclo_match.empty:
                ac_regimens.append({
                    'person_id': dox['person_id'],
                    'regimen_name': 'AC',
                    'regimen_start_date': dox_date,
                    'components': ['Doxorubicin', 'Cyclophosphamide'],
                    'exposure_ids': [dox['drug_exposure_id'], cyclo_match.iloc[0]['drug_exposure_id']]
                })
        
        return ac_regimens
    
    def _find_TCH_pattern(self, person_drugs: pd.DataFrame) -> List[Dict]:
        """Find TCH (Docetaxel + Carboplatin + Trastuzumab) pattern"""
        tch_regimens = []
        
        docetaxel = person_drugs[person_drugs['drug_concept_id'] == 1714277]
        carboplatin = person_drugs[person_drugs['drug_concept_id'] == 1713332]
        trastuzumab = person_drugs[person_drugs['drug_concept_id'] == 1396833]
        
        for _, doc in docetaxel.iterrows():
            doc_date = pd.to_datetime(doc['drug_exposure_start_date'])
            
            # Find carboplatin and trastuzumab within 3 days
            carbo_match = carboplatin[
                (pd.to_datetime(carboplatin['drug_exposure_start_date']) >= doc_date - pd.Timedelta(days=3)) &
                (pd.to_datetime(carboplatin['drug_exposure_start_date']) <= doc_date + pd.Timedelta(days=3))
            ]
            
            trast_match = trastuzumab[
                (pd.to_datetime(trastuzumab['drug_exposure_start_date']) >= doc_date - pd.Timedelta(days=3)) &
                (pd.to_datetime(trastuzumab['drug_exposure_start_date']) <= doc_date + pd.Timedelta(days=3))
            ]
            
            if not carbo_match.empty and not trast_match.empty:
                tch_regimens.append({
                    'person_id': doc['person_id'],
                    'regimen_name': 'TCH',
                    'regimen_start_date': doc_date,
                    'components': ['Docetaxel', 'Carboplatin', 'Trastuzumab'],
                    'exposure_ids': [
                        doc['drug_exposure_id'],
                        carbo_match.iloc[0]['drug_exposure_id'],
                        trast_match.iloc[0]['drug_exposure_id']
                    ]
                })
        
        return tch_regimens
    
    def _find_paclitaxel_pattern(self, person_drugs: pd.DataFrame) -> List[Dict]:
        """Find paclitaxel-based regimens"""
        pac_regimens = []
        
        paclitaxel = person_drugs[person_drugs['drug_concept_id'] == 1719091]
        
        for _, pac in paclitaxel.iterrows():
            pac_regimens.append({
                'person_id': pac['person_id'],
                'regimen_name': 'Paclitaxel',
                'regimen_start_date': pd.to_datetime(pac['drug_exposure_start_date']),
                'components': ['Paclitaxel'],
                'exposure_ids': [pac['drug_exposure_id']]
            })
        
        return pac_regimens
    
    def get_molecular_subtype_data(self, person_ids: List[int]) -> pd.DataFrame:
        """
        Get data needed to determine molecular subtype
        
        Args:
            person_ids: List of person_ids
            
        Returns:
            DataFrame with ER, PR, HER2, Ki-67 status for each patient
        """
        biomarkers = self.extract_biomarkers(person_ids)
        
        # Pivot to get one row per person with all biomarkers
        pivot = biomarkers.pivot_table(
            index='person_id',
            columns='biomarker_name',
            values=['value_name', 'value_as_number'],
            aggfunc='first'
        )
        
        # Flatten column names
        pivot.columns = ['_'.join(col).strip() for col in pivot.columns.values]
        
        return pivot.reset_index()
    
    def close(self):
        """Close database connection"""
        self.base_extractor.close()
