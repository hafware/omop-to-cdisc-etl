"""
Demographics (DM) Domain Transformer
Transforms OMOP PERSON data to SDTM DM domain
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict
import logging


class DMTransformer:
    """Transforms OMOP data to SDTM Demographics (DM) domain"""
    
    def __init__(self, study_config: Dict):
        """
        Initialize DM transformer
        
        Args:
            study_config: Study-specific configuration
        """
        self.logger = logging.getLogger(__name__)
        self.study_id = study_config.get('study_id', 'STUDY001')
        self.sponsor = study_config.get('sponsor', 'SPONSOR')
        self.reference_date = study_config.get('reference_date')  # For age calculation
        
    def transform(self, omop_data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """
        Transform OMOP person data to SDTM DM domain
        
        Args:
            omop_data: Dictionary containing OMOP tables
            
        Returns:
            DataFrame in SDTM DM format
        """
        self.logger.info("Transforming OMOP to DM domain")
        
        person_df = omop_data.get('person')
        if person_df is None or person_df.empty:
            self.logger.warning("No person data found")
            return pd.DataFrame()
        
        # Get demographics with enriched data
        dm = pd.DataFrame()
        
        # Required variables
        dm['STUDYID'] = self.study_id
        dm['DOMAIN'] = 'DM'
        dm['USUBJID'] = self._create_usubjid(person_df)
        dm['SUBJID'] = person_df['person_id'].astype(str)
        dm['RFSTDTC'] = self._get_reference_start_date(omop_data)
        dm['RFENDTC'] = self._get_reference_end_date(omop_data)
        
        # Subject characteristics
        dm['SITEID'] = self._extract_site_id(person_df)
        dm['AGE'] = self._calculate_age(person_df)
        dm['AGEU'] = 'YEARS'
        
        # Birth date (partial dates allowed in SDTM)
        dm['BRTHDTC'] = self._format_birth_date(person_df)
        
        # Sex
        dm['SEX'] = self._map_sex(person_df)
        
        # Race
        dm['RACE'] = self._map_race(person_df)
        
        # Ethnicity
        dm['ETHNIC'] = self._map_ethnicity(person_df)
        
        # Additional demographics
        dm['COUNTRY'] = self._extract_country(person_df, omop_data)
        
        # Planned vs actual arms (placeholder - needs study protocol)
        dm['ARMCD'] = None
        dm['ARM'] = None
        dm['ACTARMCD'] = None
        dm['ACTARM'] = None
        
        # Disposition
        dm['DTHFL'] = self._get_death_flag(omop_data)
        dm['DTHDTC'] = self._get_death_date(omop_data)
        
        # Reference dates for other domains
        dm['RFXSTDTC'] = dm['RFSTDTC']  # First study treatment
        dm['RFXENDTC'] = dm['RFENDTC']  # Last study treatment
        dm['RFICDTC'] = dm['RFSTDTC']   # Informed consent
        dm['RFPENDTC'] = dm['RFENDTC']  # End of participation
        
        # DM-specific dates
        dm['DMDTC'] = dm['RFSTDTC']
        dm['DMDY'] = 1
        
        # Reorder columns according to SDTM IG
        column_order = [
            'STUDYID', 'DOMAIN', 'USUBJID', 'SUBJID', 'RFSTDTC', 'RFENDTC',
            'RFXSTDTC', 'RFXENDTC', 'RFICDTC', 'RFPENDTC',
            'DTHDTC', 'DTHFL', 'SITEID', 'AGE', 'AGEU', 'SEX', 'RACE', 'ETHNIC',
            'ARMCD', 'ARM', 'ACTARMCD', 'ACTARM', 'COUNTRY', 'DMDTC', 'DMDY', 'BRTHDTC'
        ]
        
        # Add only columns that exist
        dm = dm[[col for col in column_order if col in dm.columns]]
        
        self.logger.info(f"Generated {len(dm)} DM records")
        
        return dm
    
    def _create_usubjid(self, person_df: pd.DataFrame) -> pd.Series:
        """
        Create unique subject identifier
        
        Format: STUDYID-SITEID-SUBJID
        """
        site_ids = self._extract_site_id(person_df)
        subject_ids = person_df['person_id'].astype(str)
        
        return self.study_id + '-' + site_ids + '-' + subject_ids
    
    def _extract_site_id(self, person_df: pd.DataFrame) -> pd.Series:
        """
        Extract site ID from person data
        
        Could be derived from location or provider information
        For now, use placeholder
        """
        # TODO: Implement site mapping from location or care_site
        return '001'
    
    def _calculate_age(self, person_df: pd.DataFrame) -> pd.Series:
        """
        Calculate age at reference date
        
        SDTM requires age at informed consent or study start
        """
        if self.reference_date:
            ref_date = pd.to_datetime(self.reference_date)
        else:
            # Use current date if no reference provided
            ref_date = datetime.now()
        
        # Calculate age from year of birth
        ages = ref_date.year - person_df['year_of_birth']
        
        # Adjust if month/day available
        if 'month_of_birth' in person_df.columns:
            birth_month = person_df['month_of_birth'].fillna(1)
            ages = ages - (ref_date.month < birth_month).astype(int)
            
            if 'day_of_birth' in person_df.columns:
                birth_day = person_df['day_of_birth'].fillna(1)
                same_month = ref_date.month == birth_month
                ages = ages - (same_month & (ref_date.day < birth_day)).astype(int)
        
        return ages
    
    def _format_birth_date(self, person_df: pd.DataFrame) -> pd.Series:
        """
        Format birth date in ISO 8601 format
        
        SDTM allows partial dates (e.g., "1990", "1990-06")
        """
        birth_dates = []
        
        for _, row in person_df.iterrows():
            year = row['year_of_birth']
            month = row.get('month_of_birth')
            day = row.get('day_of_birth')
            
            if pd.isna(year):
                birth_dates.append(None)
            elif pd.isna(month):
                birth_dates.append(f"{int(year):04d}")
            elif pd.isna(day):
                birth_dates.append(f"{int(year):04d}-{int(month):02d}")
            else:
                birth_dates.append(f"{int(year):04d}-{int(month):02d}-{int(day):02d}")
        
        return pd.Series(birth_dates)
    
    def _map_sex(self, person_df: pd.DataFrame) -> pd.Series:
        """
        Map OMOP gender to SDTM SEX
        
        OMOP: 8507=MALE, 8532=FEMALE, 8551=UNKNOWN, 8521=OTHER
        SDTM: M, F, U (Unknown), UNDIFFERENTIATED
        """
        sex_mapping = {
            8507: 'M',
            8532: 'F',
            8551: 'U',
            8521: 'UNDIFFERENTIATED',
            0: 'U'
        }
        
        return person_df['gender_concept_id'].map(sex_mapping).fillna('U')
    
    def _map_race(self, person_df: pd.DataFrame) -> pd.Series:
        """
        Map OMOP race to SDTM RACE
        
        SDTM controlled terminology required
        """
        race_mapping = {
            8657: 'AMERICAN INDIAN OR ALASKA NATIVE',
            8515: 'ASIAN',
            8516: 'BLACK OR AFRICAN AMERICAN',
            8557: 'NATIVE HAWAIIAN OR OTHER PACIFIC ISLANDER',
            8527: 'WHITE',
            8522: 'OTHER',
            0: 'NOT REPORTED'
        }
        
        races = person_df['race_concept_id'].map(race_mapping)
        return races.fillna('NOT REPORTED')
    
    def _map_ethnicity(self, person_df: pd.DataFrame) -> pd.Series:
        """
        Map OMOP ethnicity to SDTM ETHNIC
        
        SDTM: HISPANIC OR LATINO, NOT HISPANIC OR LATINO, NOT REPORTED, UNKNOWN
        """
        ethnicity_mapping = {
            38003563: 'HISPANIC OR LATINO',
            38003564: 'NOT HISPANIC OR LATINO',
            0: 'NOT REPORTED'
        }
        
        ethnicities = person_df['ethnicity_concept_id'].map(ethnicity_mapping)
        return ethnicities.fillna('NOT REPORTED')
    
    def _extract_country(self, person_df: pd.DataFrame, omop_data: Dict) -> pd.Series:
        """
        Extract country from location table
        
        SDTM uses 3-character ISO 3166 codes
        """
        # This would need a proper location to ISO code mapping
        # For now, return placeholder
        return 'USA'
    
    def _get_reference_start_date(self, omop_data: Dict) -> pd.Series:
        """
        Get reference start date (typically first observation)
        
        RFSTDTC = Date/Time of First Study Treatment
        """
        obs_period = omop_data.get('observation_period')
        
        if obs_period is not None and not obs_period.empty:
            # Group by person and get minimum start date
            first_dates = obs_period.groupby('person_id')['observation_period_start_date'].min()
            
            # Format as ISO 8601
            return first_dates.apply(lambda x: x.strftime('%Y-%m-%d') if pd.notna(x) else None)
        
        return None
    
    def _get_reference_end_date(self, omop_data: Dict) -> pd.Series:
        """
        Get reference end date (typically last observation)
        
        RFENDTC = Date/Time of Last Study Treatment
        """
        obs_period = omop_data.get('observation_period')
        
        if obs_period is not None and not obs_period.empty:
            # Group by person and get maximum end date
            last_dates = obs_period.groupby('person_id')['observation_period_end_date'].max()
            
            # Format as ISO 8601
            return last_dates.apply(lambda x: x.strftime('%Y-%m-%d') if pd.notna(x) else None)
        
        return None
    
    def _get_death_flag(self, omop_data: Dict) -> pd.Series:
        """
        Get death flag from death table
        
        DTHFL = Subject Death Flag (Y/N)
        """
        death_df = omop_data.get('death')
        person_df = omop_data.get('person')
        
        if death_df is not None and not death_df.empty:
            death_persons = set(death_df['person_id'].unique())
            return person_df['person_id'].apply(lambda x: 'Y' if x in death_persons else None)
        
        return None
    
    def _get_death_date(self, omop_data: Dict) -> pd.Series:
        """
        Get death date from death table
        
        DTHDTC = Date/Time of Death
        """
        death_df = omop_data.get('death')
        person_df = omop_data.get('person')
        
        if death_df is not None and not death_df.empty:
            # Create mapping of person_id to death_date
            death_dates = death_df.set_index('person_id')['death_date']
            
            # Map to person table
            return person_df['person_id'].map(death_dates).apply(
                lambda x: x.strftime('%Y-%m-%d') if pd.notna(x) else None
            )
        
        return None
    
    def validate(self, dm_df: pd.DataFrame) -> Dict:
        """
        Validate DM domain against SDTM rules
        
        Args:
            dm_df: DM domain DataFrame
            
        Returns:
            Dictionary with validation results
        """
        issues = []
        
        # Required variables
        required_vars = ['STUDYID', 'DOMAIN', 'USUBJID', 'SUBJID', 'RFSTDTC']
        for var in required_vars:
            if var not in dm_df.columns:
                issues.append(f"Missing required variable: {var}")
            elif dm_df[var].isna().any():
                issues.append(f"Null values in required variable: {var}")
        
        # Check DOMAIN value
        if 'DOMAIN' in dm_df.columns:
            if not (dm_df['DOMAIN'] == 'DM').all():
                issues.append("DOMAIN must be 'DM' for all records")
        
        # Check SEX values
        if 'SEX' in dm_df.columns:
            valid_sex = ['M', 'F', 'U', 'UNDIFFERENTIATED']
            invalid_sex = ~dm_df['SEX'].isin(valid_sex)
            if invalid_sex.any():
                issues.append(f"Invalid SEX values: {dm_df.loc[invalid_sex, 'SEX'].unique()}")
        
        # Check AGEU
        if 'AGEU' in dm_df.columns:
            valid_ageu = ['YEARS', 'MONTHS', 'WEEKS', 'DAYS']
            invalid_ageu = ~dm_df['AGEU'].isin(valid_ageu)
            if invalid_ageu.any():
                issues.append(f"Invalid AGEU values: {dm_df.loc[invalid_ageu, 'AGEU'].unique()}")
        
        # Check uniqueness of USUBJID
        if 'USUBJID' in dm_df.columns:
            if dm_df['USUBJID'].duplicated().any():
                issues.append("Duplicate USUBJID values found")
        
        # Check death flag consistency
        if 'DTHFL' in dm_df.columns and 'DTHDTC' in dm_df.columns:
            has_flag_no_date = (dm_df['DTHFL'] == 'Y') & dm_df['DTHDTC'].isna()
            if has_flag_no_date.any():
                issues.append("DTHFL='Y' but DTHDTC is missing")
        
        return {
            'valid': len(issues) == 0,
            'issue_count': len(issues),
            'issues': issues
        }
