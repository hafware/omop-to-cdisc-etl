"""
ADaM ADSL (Subject-Level Analysis Dataset) Generator
Creates ADSL from SDTM domains
"""

import pandas as pd
import numpy as np
from typing import Dict, List
import logging
from datetime import datetime, timedelta


class ADSLGenerator:
    """Generates ADaM ADSL dataset from SDTM"""
    
    def __init__(self, study_config: Dict):
        """
        Initialize ADSL generator
        
        Args:
            study_config: Study-specific configuration
        """
        self.logger = logging.getLogger(__name__)
        self.study_id = study_config.get('study_id', 'STUDY001')
        self.cutoff_date = study_config.get('data_cutoff_date')
        
    def generate(self, sdtm_domains: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """
        Generate ADSL from SDTM domains
        
        Args:
            sdtm_domains: Dictionary of SDTM domain DataFrames
            
        Returns:
            ADSL DataFrame
        """
        self.logger.info("Generating ADSL dataset")
        
        # Start with DM as base
        dm = sdtm_domains.get('DM')
        if dm is None or dm.empty:
            raise ValueError("DM domain is required for ADSL")
        
        adsl = dm.copy()
        
        # Add ADaM-specific variables
        
        # Analysis flags
        adsl = self._add_analysis_flags(adsl, sdtm_domains)
        
        # Derived treatment variables
        adsl = self._add_treatment_variables(adsl, sdtm_domains)
        
        # Derived dates
        adsl = self._add_derived_dates(adsl, sdtm_domains)
        
        # Population flags
        adsl = self._add_population_flags(adsl, sdtm_domains)
        
        # Baseline demographics
        adsl = self._add_baseline_demographics(adsl, sdtm_domains)
        
        # Study day calculations
        adsl = self._add_study_days(adsl)
        
        # Disposition information
        adsl = self._add_disposition_info(adsl, sdtm_domains)
        
        # Safety population
        adsl = self._add_safety_flags(adsl, sdtm_domains)
        
        # Analysis date/datetime
        adsl['ADT'] = pd.to_datetime(adsl['RFSTDTC']).dt.date
        adsl['ADTM'] = pd.to_datetime(adsl['RFSTDTC'])
        
        # Reorder columns
        adsl = self._reorder_columns(adsl)
        
        self.logger.info(f"Generated ADSL with {len(adsl)} subjects")
        
        return adsl
    
    def _add_analysis_flags(self, adsl: pd.DataFrame, sdtm_domains: Dict) -> pd.DataFrame:
        """
        Add analysis flags
        
        Examples: SAFFL, ITTFL, COMPLFL, RANDFL
        """
        # Safety population: all subjects who received at least one dose
        ex = sdtm_domains.get('EX')
        if ex is not None:
            treated_subjects = set(ex['USUBJID'].unique())
            adsl['SAFFL'] = adsl['USUBJID'].isin(treated_subjects).map({True: 'Y', False: 'N'})
        else:
            adsl['SAFFL'] = 'N'
        
        # Intent-to-treat population: all randomized subjects
        # This would come from randomization data
        adsl['ITTFL'] = 'Y'  # Placeholder
        
        # Completers: subjects who completed the study
        ds = sdtm_domains.get('DS')
        if ds is not None:
            completed = ds[ds['DSDECOD'] == 'COMPLETED']['USUBJID'].unique()
            adsl['COMPLFL'] = adsl['USUBJID'].isin(completed).map({True: 'Y', False: 'N'})
        else:
            adsl['COMPLFL'] = None
        
        # Randomization flag
        adsl['RANDFL'] = 'Y'  # Placeholder - would come from external data
        
        return adsl
    
    def _add_treatment_variables(self, adsl: pd.DataFrame, sdtm_domains: Dict) -> pd.DataFrame:
        """
        Add treatment-related variables
        
        TRT01P/TRT01A: Planned/Actual Treatment for Period 01
        TRTSEQP/TRTSEQA: Treatment Sequence
        """
        # These would typically come from randomization data
        # For OMOP data, we might not have this information
        
        adsl['TRT01P'] = adsl['ARM']  # Planned treatment
        adsl['TRT01A'] = adsl['ACTARM']  # Actual treatment
        adsl['TRT01PN'] = None  # Numeric version
        adsl['TRT01AN'] = None
        
        # Treatment sequence for crossover studies
        adsl['TRTSEQP'] = None
        adsl['TRTSEQA'] = None
        
        return adsl
    
    def _add_derived_dates(self, adsl: pd.DataFrame, sdtm_domains: Dict) -> pd.DataFrame:
        """
        Add derived date variables
        
        TRTSDT/TRTEDT: Treatment start/end dates
        """
        # Treatment start date (first exposure)
        ex = sdtm_domains.get('EX')
        if ex is not None and not ex.empty:
            ex_start = ex.groupby('USUBJID')['EXSTDTC'].min().to_dict()
            adsl['TRTSDT'] = adsl['USUBJID'].map(ex_start)
            
            ex_end = ex.groupby('USUBJID')['EXENDTC'].max().to_dict()
            adsl['TRTEDT'] = adsl['USUBJID'].map(ex_end)
        else:
            adsl['TRTSDT'] = adsl['RFXSTDTC']
            adsl['TRTEDT'] = adsl['RFXENDTC']
        
        # Convert to date type
        adsl['TRTSDT'] = pd.to_datetime(adsl['TRTSDT']).dt.date
        adsl['TRTEDT'] = pd.to_datetime(adsl['TRTEDT']).dt.date
        
        # Randomization date (if available)
        adsl['RANDDT'] = None  # Would come from external data
        
        return adsl
    
    def _add_population_flags(self, adsl: pd.DataFrame, sdtm_domains: Dict) -> pd.DataFrame:
        """
        Add population flags for different analysis sets
        
        FASFL: Full Analysis Set
        PPROTFL: Per-Protocol Set
        """
        # Full Analysis Set: typically same as ITT
        adsl['FASFL'] = adsl['ITTFL']
        
        # Per-Protocol: subjects without major protocol deviations
        # This would need protocol deviation data
        adsl['PPROTFL'] = 'Y'  # Placeholder
        
        # Modified ITT: various definitions depending on study
        adsl['MITTFL'] = None
        
        return adsl
    
    def _add_baseline_demographics(self, adsl: pd.DataFrame, sdtm_domains: Dict) -> pd.DataFrame:
        """
        Add baseline demographic summaries
        """
        # Age groups
        adsl['AGEGR1'] = pd.cut(
            adsl['AGE'],
            bins=[0, 18, 40, 65, 120],
            labels=['<18', '18-40', '41-65', '>65'],
            right=True
        )
        
        adsl['AGEGR1N'] = pd.cut(
            adsl['AGE'],
            bins=[0, 18, 40, 65, 120],
            labels=[1, 2, 3, 4],
            right=True
        ).astype(float)
        
        # BMI (if height and weight available from VS)
        vs = sdtm_domains.get('VS')
        if vs is not None:
            # Get baseline height and weight
            baseline_vs = vs[vs['VSBLFL'] == 'Y']
            
            height = baseline_vs[baseline_vs['VSTESTCD'] == 'HEIGHT'].set_index('USUBJID')['VSSTRESN']
            weight = baseline_vs[baseline_vs['VSTESTCD'] == 'WEIGHT'].set_index('USUBJID')['VSSTRESN']
            
            adsl['HEIGHTBL'] = adsl['USUBJID'].map(height)
            adsl['WEIGHTBL'] = adsl['USUBJID'].map(weight)
            
            # Calculate BMI: weight(kg) / (height(m))^2
            adsl['BMIBL'] = adsl['WEIGHTBL'] / ((adsl['HEIGHTBL'] / 100) ** 2)
            
            # BMI groups
            adsl['BMIBLGR1'] = pd.cut(
                adsl['BMIBL'],
                bins=[0, 18.5, 25, 30, 100],
                labels=['<18.5', '18.5-25', '25-30', '>30'],
                right=False
            )
        
        return adsl
    
    def _add_study_days(self, adsl: pd.DataFrame) -> pd.DataFrame:
        """
        Add study day calculations
        
        Study day is relative to RFSTDTC
        """
        # Duration of treatment
        if 'TRTSDT' in adsl.columns and 'TRTEDT' in adsl.columns:
            trtsdt = pd.to_datetime(adsl['TRTSDT'])
            trtedt = pd.to_datetime(adsl['TRTEDT'])
            adsl['TRTDUR'] = (trtedt - trtsdt).dt.days + 1
        
        # Duration of study participation
        rfstdt = pd.to_datetime(adsl['RFSTDTC'])
        rfendt = pd.to_datetime(adsl['RFENDTC'])
        adsl['STDUR'] = (rfendt - rfstdt).dt.days + 1
        
        return adsl
    
    def _add_disposition_info(self, adsl: pd.DataFrame, sdtm_domains: Dict) -> pd.DataFrame:
        """
        Add disposition information
        
        EOSDT: End of Study Date
        EOSSTT: End of Study Status
        DCSREAS: Discontinuation Reason
        """
        ds = sdtm_domains.get('DS')
        
        if ds is not None and not ds.empty:
            # Get last disposition record per subject
            last_ds = ds.sort_values('DSSTDTC').groupby('USUBJID').last()
            
            adsl['EOSDT'] = adsl['USUBJID'].map(last_ds['DSSTDTC']).apply(
                lambda x: pd.to_datetime(x).date() if pd.notna(x) else None
            )
            adsl['EOSSTT'] = adsl['USUBJID'].map(last_ds['DSDECOD'])
            
            # Discontinuation reason
            disc_ds = ds[ds['DSCAT'] == 'DISPOSITION EVENT']
            disc_reasons = disc_ds.groupby('USUBJID')['DSDECOD'].first()
            adsl['DCSREAS'] = adsl['USUBJID'].map(disc_reasons)
            
            # Discontinuation date
            disc_dates = disc_ds.groupby('USUBJID')['DSSTDTC'].first()
            adsl['DCSDT'] = adsl['USUBJID'].map(disc_dates).apply(
                lambda x: pd.to_datetime(x).date() if pd.notna(x) else None
            )
        
        return adsl
    
    def _add_safety_flags(self, adsl: pd.DataFrame, sdtm_domains: Dict) -> pd.DataFrame:
        """
        Add safety-related flags
        
        DTHFL: Death Flag
        AEFL: Any Adverse Event Flag
        SAEFL: Serious Adverse Event Flag
        """
        # Death flag already in DM
        # Add AE flags
        ae = sdtm_domains.get('AE')
        if ae is not None and not ae.empty:
            # Any AE
            subjects_with_ae = set(ae['USUBJID'].unique())
            adsl['AEFL'] = adsl['USUBJID'].isin(subjects_with_ae).map({True: 'Y', False: 'N'})
            
            # Serious AE
            sae = ae[ae['AESER'] == 'Y']
            subjects_with_sae = set(sae['USUBJID'].unique())
            adsl['SAEFL'] = adsl['USUBJID'].isin(subjects_with_sae).map({True: 'Y', False: 'N'})
            
            # Treatment-related AE
            rel_ae = ae[ae['AEREL'].isin(['RELATED', 'PROBABLY RELATED', 'POSSIBLY RELATED'])]
            subjects_with_rel_ae = set(rel_ae['USUBJID'].unique())
            adsl['AERELFL'] = adsl['USUBJID'].isin(subjects_with_rel_ae).map({True: 'Y', False: 'N'})
        
        return adsl
    
    def _reorder_columns(self, adsl: pd.DataFrame) -> pd.DataFrame:
        """
        Reorder columns according to ADaM ADSL standard
        """
        # Standard ADSL column order
        standard_order = [
            # Identifiers
            'STUDYID', 'USUBJID', 'SUBJID', 'SITEID',
            
            # Treatment variables
            'TRT01P', 'TRT01PN', 'TRT01A', 'TRT01AN',
            'TRTSEQP', 'TRTSEQPN', 'TRTSEQA', 'TRTSEQAN',
            
            # Population flags
            'ITTFL', 'SAFFL', 'FASFL', 'PPROTFL', 'COMPLFL', 'RANDFL',
            
            # Demographics
            'AGE', 'AGEU', 'AGEGR1', 'AGEGR1N',
            'SEX', 'RACE', 'ETHNIC',
            'HEIGHTBL', 'WEIGHTBL', 'BMIBL', 'BMIBLGR1',
            
            # Dates
            'RFSTDTC', 'RFENDTC', 'RFXSTDTC', 'RFXENDTC',
            'RFICDTC', 'RFPENDTC',
            'TRTSDT', 'TRTEDT', 'RANDDT',
            'EOSDT', 'EOSSTT',
            
            # Durations
            'TRTDUR', 'STDUR',
            
            # Disposition
            'DCSREAS', 'DCSDT',
            
            # Safety flags
            'DTHFL', 'DTHDTC', 'AEFL', 'SAEFL', 'AERELFL',
            
            # Country/Region
            'COUNTRY', 'REGION1',
            
            # Analysis dates
            'ADT', 'ADTM'
        ]
        
        # Keep only columns that exist
        existing_cols = [col for col in standard_order if col in adsl.columns]
        
        # Add any remaining columns not in standard order
        remaining_cols = [col for col in adsl.columns if col not in existing_cols]
        
        return adsl[existing_cols + remaining_cols]
    
    def validate(self, adsl: pd.DataFrame) -> Dict:
        """
        Validate ADSL dataset
        
        Args:
            adsl: ADSL DataFrame
            
        Returns:
            Validation results dictionary
        """
        issues = []
        
        # Required variables
        required_vars = ['STUDYID', 'USUBJID', 'SUBJID', 'RFSTDTC']
        for var in required_vars:
            if var not in adsl.columns:
                issues.append(f"Missing required variable: {var}")
            elif adsl[var].isna().any():
                issues.append(f"Null values in required variable: {var}")
        
        # One record per subject
        if 'USUBJID' in adsl.columns:
            if adsl['USUBJID'].duplicated().any():
                issues.append("ADSL must have one record per subject")
        
        # Population flags should be Y/N
        pop_flags = ['ITTFL', 'SAFFL', 'FASFL', 'COMPLFL', 'RANDFL']
        for flag in pop_flags:
            if flag in adsl.columns:
                invalid = ~adsl[flag].isin(['Y', 'N', None])
                if invalid.any():
                    issues.append(f"{flag} contains values other than Y/N")
        
        # Treatment dates consistency
        if all(var in adsl.columns for var in ['TRTSDT', 'TRTEDT']):
            trtsdt = pd.to_datetime(adsl['TRTSDT'])
            trtedt = pd.to_datetime(adsl['TRTEDT'])
            invalid_dates = trtedt < trtsdt
            if invalid_dates.any():
                issues.append("TRTEDT before TRTSDT for some subjects")
        
        # Age consistency
        if 'AGE' in adsl.columns:
            if (adsl['AGE'] < 0).any():
                issues.append("Negative age values found")
            if (adsl['AGE'] > 120).any():
                issues.append("Age > 120 years found")
        
        return {
            'valid': len(issues) == 0,
            'issue_count': len(issues),
            'issues': issues,
            'record_count': len(adsl)
        }
