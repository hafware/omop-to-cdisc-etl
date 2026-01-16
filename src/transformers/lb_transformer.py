"""
Laboratory Results (LB) Domain Transformer
Transforms OMOP MEASUREMENT data to SDTM LB domain
"""

import pandas as pd
import numpy as np
from typing import Dict
import logging
from datetime import datetime


class LBTransformer:
    """Transforms OMOP measurement data to SDTM Laboratory (LB) domain"""
    
    def __init__(self, study_config: Dict):
        """
        Initialize LB transformer
        
        Args:
            study_config: Study-specific configuration
        """
        self.logger = logging.getLogger(__name__)
        self.study_id = study_config.get('study_id', 'STUDY001')
        
        # LOINC codes commonly used for laboratory tests
        self.lab_categories = [
            'Laboratory',
            'Lab',
            'Clinical Chemistry',
            'Hematology',
            'Urinalysis',
            'Coagulation'
        ]
    
    def transform(self, omop_data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """
        Transform OMOP measurement data to SDTM LB domain
        
        Args:
            omop_data: Dictionary containing OMOP tables
            
        Returns:
            DataFrame in SDTM LB format
        """
        self.logger.info("Transforming OMOP to LB domain")
        
        measurement_df = omop_data.get('measurement')
        if measurement_df is None or measurement_df.empty:
            self.logger.warning("No measurement data found")
            return pd.DataFrame()
        
        # Filter for laboratory measurements only
        lb_df = self._filter_lab_measurements(measurement_df)
        
        if lb_df.empty:
            self.logger.warning("No laboratory measurements found")
            return pd.DataFrame()
        
        # Build LB domain
        lb = pd.DataFrame()
        
        # Identifiers
        lb['STUDYID'] = self.study_id
        lb['DOMAIN'] = 'LB'
        lb['USUBJID'] = self._create_usubjid(lb_df)
        lb['LBSEQ'] = self._create_sequence(lb_df)
        
        # Test information
        lb['LBTESTCD'] = self._map_test_code(lb_df)
        lb['LBTEST'] = self._map_test_name(lb_df)
        lb['LBCAT'] = self._map_category(lb_df)
        lb['LBSCAT'] = self._map_subcategory(lb_df)
        
        # Results
        lb['LBORRES'] = self._get_original_result(lb_df)
        lb['LBORRESU'] = self._get_original_unit(lb_df)
        lb['LBSTRESC'] = self._get_standard_result(lb_df)
        lb['LBSTRESN'] = self._get_numeric_result(lb_df)
        lb['LBSTRESU'] = self._get_standard_unit(lb_df)
        
        # Reference ranges
        lb['LBSTNRLO'] = lb_df['range_low']
        lb['LBSTNRHI'] = lb_df['range_high']
        lb['LBSTNRC'] = self._create_reference_range_text(lb_df)
        
        # Clinical significance
        lb['LBNRIND'] = self._determine_normal_range_indicator(lb_df)
        
        # Timing
        lb['LBDTC'] = self._format_datetime(lb_df)
        lb['LBDY'] = None  # Calculated later relative to RFSTDTC
        
        # Specimen information
        lb['LBSPEC'] = self._map_specimen_type(lb_df)
        lb['LBSPCCND'] = None  # Specimen condition
        lb['LBMETHOD'] = self._map_method(lb_df)
        
        # Fast/non-fast
        lb['LBFAST'] = None  # Fasting status
        
        # Visit information
        lb['VISITNUM'] = None  # Needs visit mapping
        lb['VISIT'] = None
        lb['LBBLFL'] = None  # Baseline flag
        
        # Source mappings
        lb['LBNAM'] = 'OMOP_CDM'
        lb['LBLOINC'] = self._get_loinc_code(lb_df)
        
        # Reorder columns
        column_order = [
            'STUDYID', 'DOMAIN', 'USUBJID', 'LBSEQ', 'LBTESTCD', 'LBTEST',
            'LBCAT', 'LBSCAT', 'LBORRES', 'LBORRESU', 'LBSTRESC', 'LBSTRESN',
            'LBSTRESU', 'LBSTNRLO', 'LBSTNRHI', 'LBSTNRC', 'LBNRIND',
            'LBSPEC', 'LBSPCCND', 'LBMETHOD', 'LBFAST', 'LBLOINC',
            'LBNAM', 'LBDTC', 'LBDY', 'VISITNUM', 'VISIT', 'LBBLFL'
        ]
        
        lb = lb[[col for col in column_order if col in lb.columns]]
        
        self.logger.info(f"Generated {len(lb)} LB records")
        
        return lb
    
    def _filter_lab_measurements(self, measurement_df: pd.DataFrame) -> pd.DataFrame:
        """
        Filter measurements to include only laboratory tests
        
        Uses measurement_type and domain to identify lab tests
        """
        # Filter by measurement type
        if 'measurement_type' in measurement_df.columns:
            lab_mask = measurement_df['measurement_type'].str.contains(
                '|'.join(self.lab_categories), 
                case=False, 
                na=False
            )
        else:
            # If no type available, try to infer from vocabulary
            lab_mask = measurement_df['vocabulary'].isin(['LOINC', 'CPT4'])
        
        return measurement_df[lab_mask].copy()
    
    def _create_usubjid(self, lb_df: pd.DataFrame) -> pd.Series:
        """Create unique subject identifier"""
        # Assuming person_id format, should match DM domain
        return self.study_id + '-001-' + lb_df['person_id'].astype(str)
    
    def _create_sequence(self, lb_df: pd.DataFrame) -> pd.Series:
        """
        Create sequence number for each lab result per subject
        
        LBSEQ is unique within subject
        """
        lb_df = lb_df.sort_values(['person_id', 'measurement_datetime'])
        lb_df['LBSEQ'] = lb_df.groupby('person_id').cumcount() + 1
        return lb_df['LBSEQ']
    
    def _map_test_code(self, lb_df: pd.DataFrame) -> pd.Series:
        """
        Map to standard test codes
        
        LBTESTCD is typically a short code (e.g., 'GLUC', 'HGB', 'WBC')
        """
        # This would need a comprehensive mapping table
        # For now, use LOINC code or create from concept_code
        test_codes = lb_df['measurement_code'].copy()
        
        # Standardize format (uppercase, no special chars)
        test_codes = test_codes.str.upper().str.replace('-', '').str[:8]
        
        return test_codes
    
    def _map_test_name(self, lb_df: pd.DataFrame) -> pd.Series:
        """
        Map to standard test names
        
        LBTEST is the full descriptive name
        """
        return lb_df['measurement_name'].fillna('')
    
    def _map_category(self, lb_df: pd.DataFrame) -> pd.Series:
        """
        Map to laboratory category
        
        Categories: CHEMISTRY, HEMATOLOGY, URINALYSIS, etc.
        """
        # This would need intelligent categorization
        # Based on measurement type or LOINC classification
        categories = []
        
        for _, row in lb_df.iterrows():
            test_name = str(row.get('measurement_name', '')).upper()
            
            if any(x in test_name for x in ['GLUCOSE', 'SODIUM', 'POTASSIUM', 'CREATININE']):
                categories.append('CHEMISTRY')
            elif any(x in test_name for x in ['HEMOGLOBIN', 'HEMATOCRIT', 'WBC', 'RBC', 'PLATELET']):
                categories.append('HEMATOLOGY')
            elif any(x in test_name for x in ['URINE', 'URINALYSIS']):
                categories.append('URINALYSIS')
            elif any(x in test_name for x in ['PT', 'PTT', 'INR']):
                categories.append('COAGULATION')
            else:
                categories.append('CHEMISTRY')  # Default
        
        return pd.Series(categories)
    
    def _map_subcategory(self, lb_df: pd.DataFrame) -> pd.Series:
        """Map to laboratory subcategory"""
        # Could be panel names or more specific groupings
        return None
    
    def _get_original_result(self, lb_df: pd.DataFrame) -> pd.Series:
        """
        Get original result as collected
        
        LBORRES can be numeric or character
        """
        # Prefer value_source_value, fallback to value_as_number
        if 'value_source_value' in lb_df.columns:
            results = lb_df['value_source_value'].fillna(lb_df['value_as_number'].astype(str))
        else:
            results = lb_df['value_as_number'].astype(str)
        
        # Handle qualitative results
        if 'value_as_name' in lb_df.columns:
            qual_mask = lb_df['value_as_number'].isna() & lb_df['value_as_name'].notna()
            results.loc[qual_mask] = lb_df.loc[qual_mask, 'value_as_name']
        
        return results
    
    def _get_original_unit(self, lb_df: pd.DataFrame) -> pd.Series:
        """Get original unit as collected"""
        if 'unit_source_value' in lb_df.columns:
            return lb_df['unit_source_value'].fillna(lb_df.get('unit', ''))
        return lb_df.get('unit', '')
    
    def _get_standard_result(self, lb_df: pd.DataFrame) -> pd.Series:
        """
        Get standardized result in character format
        
        LBSTRESC includes operators (e.g., '<5', '>100')
        """
        results = self._get_original_result(lb_df).copy()
        
        # Add operators if present
        if 'operator' in lb_df.columns:
            has_operator = lb_df['operator'].notna()
            results.loc[has_operator] = lb_df.loc[has_operator, 'operator'] + results.loc[has_operator]
        
        return results
    
    def _get_numeric_result(self, lb_df: pd.DataFrame) -> pd.Series:
        """
        Get numeric result for analysis
        
        LBSTRESN is numeric only
        """
        return lb_df['value_as_number']
    
    def _get_standard_unit(self, lb_df: pd.DataFrame) -> pd.Series:
        """
        Get standardized unit (UCUM)
        
        LBSTRESU should be in UCUM format
        """
        # This would need unit conversion mapping
        # For now, return unit as-is
        units = lb_df.get('unit', '')
        
        # Basic UCUM standardization
        unit_map = {
            'mg/dL': 'mg/dL',
            'g/dL': 'g/dL',
            'mmol/L': 'mmol/L',
            'mg/L': 'mg/L',
            '/uL': '10*3/uL',
            'cells/uL': '10*3/uL',
            '%': '%',
            'seconds': 's'
        }
        
        return units.map(unit_map).fillna(units)
    
    def _create_reference_range_text(self, lb_df: pd.DataFrame) -> pd.Series:
        """
        Create reference range text
        
        LBSTNRC example: "60-100"
        """
        ranges = []
        
        for _, row in lb_df.iterrows():
            low = row.get('range_low')
            high = row.get('range_high')
            
            if pd.notna(low) and pd.notna(high):
                ranges.append(f"{low}-{high}")
            elif pd.notna(low):
                ranges.append(f">{low}")
            elif pd.notna(high):
                ranges.append(f"<{high}")
            else:
                ranges.append(None)
        
        return pd.Series(ranges)
    
    def _determine_normal_range_indicator(self, lb_df: pd.DataFrame) -> pd.Series:
        """
        Determine if result is normal, high, or low
        
        LBNRIND: NORMAL, HIGH, LOW, ABNORMAL
        """
        indicators = []
        
        for _, row in lb_df.iterrows():
            value = row.get('value_as_number')
            low = row.get('range_low')
            high = row.get('range_high')
            
            if pd.isna(value):
                indicators.append(None)
            elif pd.notna(low) and value < low:
                indicators.append('LOW')
            elif pd.notna(high) and value > high:
                indicators.append('HIGH')
            elif pd.notna(low) or pd.notna(high):
                indicators.append('NORMAL')
            else:
                indicators.append(None)
        
        return pd.Series(indicators)
    
    def _format_datetime(self, lb_df: pd.DataFrame) -> pd.Series:
        """
        Format measurement datetime in ISO 8601
        
        LBDTC example: "2023-01-15T10:30:00"
        """
        if 'measurement_datetime' in lb_df.columns:
            return lb_df['measurement_datetime'].apply(
                lambda x: x.strftime('%Y-%m-%dT%H:%M:%S') if pd.notna(x) else None
            )
        elif 'measurement_date' in lb_df.columns:
            return lb_df['measurement_date'].apply(
                lambda x: x.strftime('%Y-%m-%d') if pd.notna(x) else None
            )
        return None
    
    def _map_specimen_type(self, lb_df: pd.DataFrame) -> pd.Series:
        """
        Map specimen type
        
        LBSPEC: SERUM, PLASMA, WHOLE BLOOD, URINE, etc.
        """
        # Would need specimen table join
        # For now, infer from test type
        specimens = []
        
        for _, row in lb_df.iterrows():
            test_name = str(row.get('measurement_name', '')).upper()
            
            if 'URINE' in test_name:
                specimens.append('URINE')
            elif any(x in test_name for x in ['GLUCOSE', 'CHEMISTRY']):
                specimens.append('SERUM')
            elif any(x in test_name for x in ['CBC', 'HEMATOLOGY', 'WBC', 'RBC']):
                specimens.append('WHOLE BLOOD')
            else:
                specimens.append('SERUM')  # Default
        
        return pd.Series(specimens)
    
    def _map_method(self, lb_df: pd.DataFrame) -> pd.Series:
        """Map laboratory method/procedure"""
        # Would need additional OMOP data
        return None
    
    def _get_loinc_code(self, lb_df: pd.DataFrame) -> pd.Series:
        """
        Get LOINC code if available
        
        LBLOINC is supplemental qualifier
        """
        if 'vocabulary' in lb_df.columns:
            loinc_mask = lb_df['vocabulary'] == 'LOINC'
            loinc_codes = lb_df['measurement_code'].where(loinc_mask)
            return loinc_codes
        return None
    
    def validate(self, lb_df: pd.DataFrame) -> Dict:
        """
        Validate LB domain
        
        Args:
            lb_df: LB domain DataFrame
            
        Returns:
            Dictionary with validation results
        """
        issues = []
        
        # Required variables
        required_vars = ['STUDYID', 'DOMAIN', 'USUBJID', 'LBSEQ', 'LBTESTCD', 'LBTEST']
        for var in required_vars:
            if var not in lb_df.columns:
                issues.append(f"Missing required variable: {var}")
            elif var != 'LBTEST' and lb_df[var].isna().any():
                issues.append(f"Null values in required variable: {var}")
        
        # Check DOMAIN
        if 'DOMAIN' in lb_df.columns:
            if not (lb_df['DOMAIN'] == 'LB').all():
                issues.append("DOMAIN must be 'LB'")
        
        # Check numeric consistency
        if all(var in lb_df.columns for var in ['LBSTRESN', 'LBSTRESU']):
            has_num_no_unit = lb_df['LBSTRESN'].notna() & lb_df['LBSTRESU'].isna()
            if has_num_no_unit.any():
                issues.append("LBSTRESN present but LBSTRESU missing")
        
        # Check sequence uniqueness per subject
        if all(var in lb_df.columns for var in ['USUBJID', 'LBSEQ']):
            dup_seq = lb_df.groupby('USUBJID')['LBSEQ'].apply(lambda x: x.duplicated().any())
            if dup_seq.any():
                issues.append("Duplicate LBSEQ within subject")
        
        return {
            'valid': len(issues) == 0,
            'issue_count': len(issues),
            'issues': issues
        }
