#!/usr/bin/env python3
"""
Example Usage Script
Demonstrates how to use the OMOP to CDISC ETL pipeline
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from extractors.omop_extractor import OMOPExtractor
from transformers.dm_transformer import DMTransformer
from transformers.lb_transformer import LBTransformer
from generators.adsl_generator import ADSLGenerator
import yaml


def example_1_basic_dm_extraction():
    """
    Example 1: Basic Demographics Extraction and Transformation
    """
    print("=" * 60)
    print("Example 1: Demographics (DM) Domain")
    print("=" * 60)
    
    # Load configuration
    with open('config/study_config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Initialize extractor
    extractor = OMOPExtractor(config['omop_database'])
    
    # Extract demographics data
    print("\n1. Extracting data from OMOP...")
    omop_data = {
        'person': extractor.extract_demographics(),
        'observation_period': extractor.extract_table('observation_period'),
        'death': extractor.extract_table('death')
    }
    
    print(f"   - Extracted {len(omop_data['person'])} persons")
    
    # Transform to SDTM DM
    print("\n2. Transforming to SDTM DM domain...")
    dm_transformer = DMTransformer(config['study_info'])
    dm = dm_transformer.transform(omop_data)
    
    print(f"   - Generated {len(dm)} DM records")
    print(f"   - Columns: {', '.join(dm.columns[:10])}...")
    
    # Validate
    print("\n3. Validating DM domain...")
    validation = dm_transformer.validate(dm)
    
    if validation['valid']:
        print("   ✓ All validations passed")
    else:
        print(f"   ⚠ Found {validation['issue_count']} issues:")
        for issue in validation['issues'][:5]:
            print(f"     - {issue}")
    
    # Preview data
    print("\n4. Preview of DM data:")
    print(dm[['USUBJID', 'AGE', 'SEX', 'RACE', 'RFSTDTC']].head())
    
    # Save to file
    output_path = Path('output/sdtm/dm.csv')
    output_path.parent.mkdir(parents=True, exist_ok=True)
    dm.to_csv(output_path, index=False)
    print(f"\n5. Saved to: {output_path}")
    
    extractor.close()
    return dm


def example_2_laboratory_with_filtering():
    """
    Example 2: Laboratory Results with Filtering
    """
    print("\n" + "=" * 60)
    print("Example 2: Laboratory Results (LB) Domain")
    print("=" * 60)
    
    # Load configuration
    with open('config/study_config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    # Initialize extractor
    extractor = OMOPExtractor(config['omop_database'])
    
    # Extract specific subjects (example: first 100)
    print("\n1. Extracting laboratory data for specific subjects...")
    
    # Get first 100 person_ids
    person_df = extractor.extract_table('person')
    person_ids = person_df['person_id'].head(100).tolist()
    
    # Extract measurements
    omop_data = {
        'measurement': extractor.extract_measurements(
            person_ids=person_ids,
            measurement_types=['Laboratory', 'Lab']
        ),
        'concept': extractor.extract_table('concept')
    }
    
    print(f"   - Extracted {len(omop_data['measurement'])} measurements")
    
    # Transform to SDTM LB
    print("\n2. Transforming to SDTM LB domain...")
    lb_transformer = LBTransformer(config['study_info'])
    lb = lb_transformer.transform(omop_data)
    
    print(f"   - Generated {len(lb)} LB records")
    
    # Show test breakdown
    print("\n3. Test breakdown:")
    test_counts = lb.groupby('LBTEST').size().sort_values(ascending=False)
    print(test_counts.head(10))
    
    # Validate
    print("\n4. Validating LB domain...")
    validation = lb_transformer.validate(lb)
    
    if validation['valid']:
        print("   ✓ All validations passed")
    else:
        print(f"   ⚠ Found {validation['issue_count']} issues")
    
    # Save
    output_path = Path('output/sdtm/lb.csv')
    lb.to_csv(output_path, index=False)
    print(f"\n5. Saved to: {output_path}")
    
    extractor.close()
    return lb


def example_3_generate_adsl():
    """
    Example 3: Generate ADaM ADSL from SDTM
    """
    print("\n" + "=" * 60)
    print("Example 3: Generate ADaM ADSL")
    print("=" * 60)
    
    # Load configuration
    with open('config/study_config.yaml', 'r') as f:
        config = yaml.safe_load(f)
    
    print("\n1. Loading SDTM domains...")
    
    # In real scenario, would load from files
    # For demo, we'll use the DM we just created
    import pandas as pd
    
    sdtm_domains = {
        'DM': pd.read_csv('output/sdtm/dm.csv'),
        # Would also load: SV, EX, AE, DS, etc.
    }
    
    print(f"   - Loaded DM with {len(sdtm_domains['DM'])} subjects")
    
    # Generate ADSL
    print("\n2. Generating ADSL...")
    adsl_generator = ADSLGenerator(config['study_info'])
    adsl = adsl_generator.generate(sdtm_domains)
    
    print(f"   - Generated ADSL with {len(adsl)} subjects")
    print(f"   - Variables: {len(adsl.columns)}")
    
    # Show population flags
    print("\n3. Population flags summary:")
    flag_vars = ['SAFFL', 'ITTFL', 'FASFL', 'COMPLFL']
    for flag in flag_vars:
        if flag in adsl.columns:
            counts = adsl[flag].value_counts()
            print(f"   - {flag}: {dict(counts)}")
    
    # Validate
    print("\n4. Validating ADSL...")
    validation = adsl_generator.validate(adsl)
    
    if validation['valid']:
        print("   ✓ All validations passed")
    else:
        print(f"   ⚠ Found {validation['issue_count']} issues")
    
    # Demographics summary
    print("\n5. Demographics summary:")
    print(f"   - Mean age: {adsl['AGE'].mean():.1f} years")
    print(f"   - Sex distribution:")
    print(adsl['SEX'].value_counts().to_dict())
    
    # Save
    output_path = Path('output/adam/adsl.csv')
    output_path.parent.mkdir(parents=True, exist_ok=True)
    adsl.to_csv(output_path, index=False)
    print(f"\n6. Saved to: {output_path}")
    
    return adsl


def example_4_full_study_pipeline():
    """
    Example 4: Full Study Pipeline
    """
    print("\n" + "=" * 60)
    print("Example 4: Full Study Pipeline")
    print("=" * 60)
    
    from main import OMOPtoCDISCETL
    
    # Initialize ETL
    print("\n1. Initializing ETL pipeline...")
    etl = OMOPtoCDISCETL('config/study_config.yaml')
    
    # Run full pipeline
    print("\n2. Running full ETL pipeline...")
    success = etl.run_full_pipeline()
    
    if success:
        print("\n✓ ETL completed successfully!")
    else:
        print("\n✗ ETL encountered errors")
    
    return success


def example_5_domain_specific():
    """
    Example 5: Process Specific Domains Only
    """
    print("\n" + "=" * 60)
    print("Example 5: Process Specific Domains")
    print("=" * 60)
    
    from main import OMOPtoCDISCETL
    
    # Initialize ETL
    etl = OMOPtoCDISCETL('config/study_config.yaml')
    
    # Process only vital signs and laboratory
    print("\n1. Processing VS and LB domains...")
    domains = ['VS', 'LB']
    
    results = etl.run_domain_specific(domains)
    
    print("\n2. Results:")
    for domain, result in results.items():
        if result['status'] == 'success':
            print(f"   ✓ {domain}: {result['output']}")
        else:
            print(f"   ✗ {domain}: {result['error']}")
    
    return results


def example_6_custom_transformations():
    """
    Example 6: Custom Transformations and Derivations
    """
    print("\n" + "=" * 60)
    print("Example 6: Custom Transformations")
    print("=" * 60)
    
    import pandas as pd
    from datetime import datetime, timedelta
    
    # Load DM
    dm = pd.read_csv('output/sdtm/dm.csv')
    
    print("\n1. Original DM data:")
    print(f"   - Records: {len(dm)}")
    
    # Custom transformation: Add derived age groups
    print("\n2. Adding custom age groups...")
    
    def custom_age_group(age):
        if age < 18:
            return 'PEDIATRIC'
        elif age < 65:
            return 'ADULT'
        else:
            return 'ELDERLY'
    
    dm['AGE_GROUP'] = dm['AGE'].apply(custom_age_group)
    
    print("   Age group distribution:")
    print(dm['AGE_GROUP'].value_counts().to_dict())
    
    # Custom transformation: Calculate study duration
    print("\n3. Calculating study duration...")
    
    dm['RFSTDTC'] = pd.to_datetime(dm['RFSTDTC'])
    dm['RFENDTC'] = pd.to_datetime(dm['RFENDTC'])
    dm['STUDY_DURATION'] = (dm['RFENDTC'] - dm['RFSTDTC']).dt.days
    
    print(f"   - Mean duration: {dm['STUDY_DURATION'].mean():.1f} days")
    print(f"   - Median duration: {dm['STUDY_DURATION'].median():.1f} days")
    
    # Save enhanced DM
    dm.to_csv('output/sdtm/dm_enhanced.csv', index=False)
    print("\n4. Saved enhanced DM to: output/sdtm/dm_enhanced.csv")
    
    return dm


def main():
    """
    Run all examples
    """
    print("\n" + "=" * 80)
    print("OMOP to CDISC ETL - Usage Examples")
    print("=" * 80)
    
    # Example 1: Basic DM transformation
    try:
        dm = example_1_basic_dm_extraction()
    except Exception as e:
        print(f"\nExample 1 failed: {str(e)}")
        dm = None
    
    # Example 2: Laboratory with filtering
    try:
        lb = example_2_laboratory_with_filtering()
    except Exception as e:
        print(f"\nExample 2 failed: {str(e)}")
        lb = None
    
    # Example 3: Generate ADSL
    if dm is not None:
        try:
            adsl = example_3_generate_adsl()
        except Exception as e:
            print(f"\nExample 3 failed: {str(e)}")
            adsl = None
    
    # Example 6: Custom transformations
    if dm is not None:
        try:
            dm_enhanced = example_6_custom_transformations()
        except Exception as e:
            print(f"\nExample 6 failed: {str(e)}")
    
    print("\n" + "=" * 80)
    print("Examples completed!")
    print("=" * 80)
    print("\nTo run the full pipeline:")
    print("  python src/main.py --config config/study_config.yaml")
    print("\nTo run specific domains:")
    print("  python src/main.py --domains DM,VS,LB")
    print("\nFor more options:")
    print("  python src/main.py --help")


if __name__ == '__main__':
    # Create output directories
    Path('output/sdtm').mkdir(parents=True, exist_ok=True)
    Path('output/adam').mkdir(parents=True, exist_ok=True)
    Path('output/logs').mkdir(parents=True, exist_ok=True)
    
    # Note: These examples assume OMOP database is configured
    # Update config/study_config.yaml with your database credentials
    
    print("\n" + "!" * 80)
    print("IMPORTANT: Before running these examples:")
    print("1. Update config/study_config.yaml with your OMOP database credentials")
    print("2. Ensure the OMOP database is accessible")
    print("3. Install required dependencies: pip install -r requirements.txt")
    print("!" * 80)
    
    response = input("\nHave you configured the database connection? (y/n): ")
    
    if response.lower() == 'y':
        main()
    else:
        print("\nPlease configure config/study_config.yaml first, then run:")
        print("  python examples.py")
