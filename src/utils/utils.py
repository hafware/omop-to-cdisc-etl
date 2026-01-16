"""
Utility Functions
Common utilities for OMOP to CDISC ETL
"""

import pandas as pd
import numpy as np
from datetime import datetime, date, timedelta
from typing import Optional, Union, List, Dict
import logging
import re


class DateUtils:
    """Utilities for date/time handling"""
    
    @staticmethod
    def to_iso8601(dt: Union[datetime, date, str, None], 
                   include_time: bool = False) -> Optional[str]:
        """
        Convert date/datetime to ISO 8601 format
        
        Args:
            dt: Date/datetime object or string
            include_time: Include time component
            
        Returns:
            ISO 8601 formatted string or None
        """
        if pd.isna(dt) or dt is None:
            return None
        
        if isinstance(dt, str):
            try:
                dt = pd.to_datetime(dt)
            except:
                return None
        
        if isinstance(dt, datetime):
            if include_time:
                return dt.strftime('%Y-%m-%dT%H:%M:%S')
            else:
                return dt.strftime('%Y-%m-%d')
        elif isinstance(dt, date):
            return dt.strftime('%Y-%m-%d')
        
        return None
    
    @staticmethod
    def calculate_study_day(event_date: Union[datetime, date, str],
                           reference_date: Union[datetime, date, str]) -> Optional[int]:
        """
        Calculate study day relative to reference date
        
        SDTM rules:
        - Day 1 is the first day of the reference period
        - Days before reference are negative
        - There is no Day 0
        
        Args:
            event_date: Event date
            reference_date: Reference start date
            
        Returns:
            Study day (integer) or None
        """
        if pd.isna(event_date) or pd.isna(reference_date):
            return None
        
        event_dt = pd.to_datetime(event_date)
        ref_dt = pd.to_datetime(reference_date)
        
        diff = (event_dt - ref_dt).days
        
        if diff >= 0:
            return diff + 1  # Day 1, 2, 3, ...
        else:
            return diff  # -1, -2, -3, ...
    
    @staticmethod
    def format_partial_date(year: Optional[int],
                           month: Optional[int] = None,
                           day: Optional[int] = None) -> Optional[str]:
        """
        Format partial date in ISO 8601
        
        Args:
            year: Year (required if any date component)
            month: Month (optional)
            day: Day (optional)
            
        Returns:
            Partial date string (YYYY, YYYY-MM, or YYYY-MM-DD)
        """
        if pd.isna(year):
            return None
        
        year_str = f"{int(year):04d}"
        
        if pd.isna(month):
            return year_str
        
        month_str = f"{int(month):02d}"
        
        if pd.isna(day):
            return f"{year_str}-{month_str}"
        
        day_str = f"{int(day):02d}"
        return f"{year_str}-{month_str}-{day_str}"
    
    @staticmethod
    def calculate_age(birth_year: int,
                     birth_month: Optional[int],
                     birth_day: Optional[int],
                     reference_date: Union[datetime, date, str]) -> Optional[int]:
        """
        Calculate age at reference date
        
        Args:
            birth_year: Year of birth
            birth_month: Month of birth (optional)
            birth_day: Day of birth (optional)
            reference_date: Date to calculate age at
            
        Returns:
            Age in years
        """
        if pd.isna(birth_year):
            return None
        
        ref_date = pd.to_datetime(reference_date)
        
        # Default to January 1 if month/day not provided
        birth_month = int(birth_month) if not pd.isna(birth_month) else 1
        birth_day = int(birth_day) if not pd.isna(birth_day) else 1
        
        age = ref_date.year - int(birth_year)
        
        # Adjust if birthday hasn't occurred yet this year
        if (ref_date.month < birth_month or 
            (ref_date.month == birth_month and ref_date.day < birth_day)):
            age -= 1
        
        return age


class SDTMUtils:
    """Utilities for SDTM-specific operations"""
    
    @staticmethod
    def create_usubjid(study_id: str, site_id: str, subject_id: str) -> str:
        """
        Create unique subject identifier
        
        Format: STUDYID-SITEID-SUBJID
        
        Args:
            study_id: Study identifier
            site_id: Site identifier
            subject_id: Subject identifier
            
        Returns:
            USUBJID string
        """
        return f"{study_id}-{site_id}-{subject_id}"
    
    @staticmethod
    def create_sequence(df: pd.DataFrame, 
                       group_by: str = 'USUBJID',
                       seq_var: str = 'SEQ') -> pd.Series:
        """
        Create sequence numbers within groups
        
        Args:
            df: DataFrame
            group_by: Variable to group by (typically USUBJID)
            seq_var: Name of sequence variable
            
        Returns:
            Series with sequence numbers
        """
        return df.groupby(group_by).cumcount() + 1
    
    @staticmethod
    def determine_baseline_flag(df: pd.DataFrame,
                               usubjid_var: str = 'USUBJID',
                               date_var: str = 'DTC',
                               reference_date_var: str = 'RFSTDTC',
                               flag_var: str = 'BLFL') -> pd.Series:
        """
        Determine baseline flag
        
        Baseline is typically the last value before or on reference date
        
        Args:
            df: DataFrame
            usubjid_var: Subject ID variable
            date_var: Date variable for the record
            reference_date_var: Reference start date variable
            flag_var: Name for baseline flag variable
            
        Returns:
            Series with 'Y' for baseline records, None otherwise
        """
        df = df.copy()
        df[date_var] = pd.to_datetime(df[date_var])
        df[reference_date_var] = pd.to_datetime(df[reference_date_var])
        
        # Filter to records on or before reference date
        baseline_candidates = df[df[date_var] <= df[reference_date_var]].copy()
        
        # Get last record per subject
        baseline_idx = baseline_candidates.groupby(usubjid_var)[date_var].idxmax()
        
        # Create flag
        flags = pd.Series(None, index=df.index)
        flags.loc[baseline_idx] = 'Y'
        
        return flags
    
    @staticmethod
    def standardize_test_code(concept_code: str, max_length: int = 8) -> str:
        """
        Standardize test codes for SDTM
        
        Args:
            concept_code: Original concept code
            max_length: Maximum length for test code
            
        Returns:
            Standardized test code
        """
        if pd.isna(concept_code):
            return None
        
        # Convert to uppercase
        code = str(concept_code).upper()
        
        # Remove special characters
        code = re.sub(r'[^A-Z0-9]', '', code)
        
        # Truncate if needed
        if len(code) > max_length:
            code = code[:max_length]
        
        return code
    
    @staticmethod
    def map_controlled_term(value: Union[str, int],
                           mapping_dict: Dict,
                           default: Optional[str] = None) -> Optional[str]:
        """
        Map value to CDISC controlled terminology
        
        Args:
            value: Value to map
            mapping_dict: Dictionary of mappings
            default: Default value if not found
            
        Returns:
            Mapped controlled term
        """
        if pd.isna(value):
            return default
        
        return mapping_dict.get(value, default)


class ValidationUtils:
    """Utilities for data validation"""
    
    @staticmethod
    def check_required_variables(df: pd.DataFrame, 
                                required_vars: List[str]) -> List[str]:
        """
        Check for required variables
        
        Args:
            df: DataFrame to check
            required_vars: List of required variable names
            
        Returns:
            List of missing variables
        """
        return [var for var in required_vars if var not in df.columns]
    
    @staticmethod
    def check_null_values(df: pd.DataFrame, 
                         required_vars: List[str]) -> Dict[str, int]:
        """
        Check for null values in required variables
        
        Args:
            df: DataFrame to check
            required_vars: List of required variable names
            
        Returns:
            Dictionary of variable: null_count
        """
        null_counts = {}
        for var in required_vars:
            if var in df.columns:
                null_count = df[var].isna().sum()
                if null_count > 0:
                    null_counts[var] = null_count
        return null_counts
    
    @staticmethod
    def check_uniqueness(df: pd.DataFrame, key_vars: List[str]) -> int:
        """
        Check uniqueness of key variables
        
        Args:
            df: DataFrame to check
            key_vars: List of key variable names
            
        Returns:
            Number of duplicate records
        """
        return df.duplicated(subset=key_vars).sum()
    
    @staticmethod
    def check_controlled_terms(df: pd.DataFrame,
                              var: str,
                              valid_terms: List[str]) -> List[str]:
        """
        Check if values match controlled terminology
        
        Args:
            df: DataFrame to check
            var: Variable name
            valid_terms: List of valid terms
            
        Returns:
            List of invalid terms found
        """
        if var not in df.columns:
            return []
        
        values = df[var].dropna().unique()
        invalid = [v for v in values if v not in valid_terms]
        return invalid
    
    @staticmethod
    def check_date_format(df: pd.DataFrame, date_var: str) -> List[int]:
        """
        Check if dates are in valid ISO 8601 format
        
        Args:
            df: DataFrame to check
            date_var: Date variable name
            
        Returns:
            List of row indices with invalid dates
        """
        if date_var not in df.columns:
            return []
        
        invalid_rows = []
        
        for idx, value in df[date_var].items():
            if pd.isna(value):
                continue
            
            # ISO 8601 regex pattern
            pattern = r'^\d{4}(-\d{2}(-\d{2}(T\d{2}:\d{2}(:\d{2})?)?)?)?$'
            
            if not re.match(pattern, str(value)):
                invalid_rows.append(idx)
        
        return invalid_rows
    
    @staticmethod
    def check_date_chronology(df: pd.DataFrame,
                            start_var: str,
                            end_var: str) -> List[int]:
        """
        Check if start dates are before end dates
        
        Args:
            df: DataFrame to check
            start_var: Start date variable
            end_var: End date variable
            
        Returns:
            List of row indices with invalid chronology
        """
        if start_var not in df.columns or end_var not in df.columns:
            return []
        
        df_check = df[[start_var, end_var]].copy()
        df_check[start_var] = pd.to_datetime(df_check[start_var], errors='coerce')
        df_check[end_var] = pd.to_datetime(df_check[end_var], errors='coerce')
        
        # Check where both dates exist and start > end
        invalid = df_check[
            df_check[start_var].notna() & 
            df_check[end_var].notna() & 
            (df_check[start_var] > df_check[end_var])
        ]
        
        return invalid.index.tolist()


class DataQualityUtils:
    """Utilities for data quality checks"""
    
    @staticmethod
    def calculate_missingness(df: pd.DataFrame) -> pd.Series:
        """
        Calculate missingness percentage for each variable
        
        Args:
            df: DataFrame to analyze
            
        Returns:
            Series with variable: missingness_percent
        """
        return (df.isna().sum() / len(df) * 100).sort_values(ascending=False)
    
    @staticmethod
    def detect_outliers(series: pd.Series,
                       method: str = 'iqr',
                       threshold: float = 3.0) -> pd.Series:
        """
        Detect outliers in numeric series
        
        Args:
            series: Numeric series to check
            method: 'iqr' or 'zscore'
            threshold: Threshold for outlier detection
            
        Returns:
            Boolean series (True for outliers)
        """
        if method == 'iqr':
            Q1 = series.quantile(0.25)
            Q3 = series.quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - threshold * IQR
            upper_bound = Q3 + threshold * IQR
            return (series < lower_bound) | (series > upper_bound)
        
        elif method == 'zscore':
            z_scores = np.abs((series - series.mean()) / series.std())
            return z_scores > threshold
        
        else:
            raise ValueError(f"Unknown method: {method}")
    
    @staticmethod
    def summarize_numeric(df: pd.DataFrame, var: str) -> Dict:
        """
        Summarize numeric variable
        
        Args:
            df: DataFrame
            var: Variable name
            
        Returns:
            Dictionary with summary statistics
        """
        if var not in df.columns:
            return {}
        
        series = df[var].dropna()
        
        return {
            'count': len(series),
            'missing': df[var].isna().sum(),
            'mean': series.mean(),
            'std': series.std(),
            'min': series.min(),
            'q1': series.quantile(0.25),
            'median': series.median(),
            'q3': series.quantile(0.75),
            'max': series.max()
        }
    
    @staticmethod
    def compare_distributions(df1: pd.DataFrame,
                            df2: pd.DataFrame,
                            var: str) -> Dict:
        """
        Compare distributions between two datasets
        
        Args:
            df1: First DataFrame
            df2: Second DataFrame
            var: Variable to compare
            
        Returns:
            Dictionary with comparison metrics
        """
        if var not in df1.columns or var not in df2.columns:
            return {}
        
        summary1 = DataQualityUtils.summarize_numeric(df1, var)
        summary2 = DataQualityUtils.summarize_numeric(df2, var)
        
        return {
            'df1': summary1,
            'df2': summary2,
            'mean_diff': summary2['mean'] - summary1['mean'],
            'median_diff': summary2['median'] - summary1['median']
        }


class LoggingUtils:
    """Utilities for logging"""
    
    @staticmethod
    def setup_logger(name: str, 
                    level: str = 'INFO',
                    log_file: Optional[str] = None) -> logging.Logger:
        """
        Set up logger with consistent formatting
        
        Args:
            name: Logger name
            level: Logging level
            log_file: Optional log file path
            
        Returns:
            Configured logger
        """
        logger = logging.getLogger(name)
        logger.setLevel(getattr(logging, level.upper()))
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(getattr(logging, level.upper()))
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)
        
        # File handler if specified
        if log_file:
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(getattr(logging, level.upper()))
            file_handler.setFormatter(formatter)
            logger.addHandler(file_handler)
        
        return logger
