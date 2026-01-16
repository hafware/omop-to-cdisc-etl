#!/usr/bin/env python3
"""
OMOP to CDISC ETL - Main Orchestrator
Converts OMOP-CDM 5.4 data to CDISC SDTM and ADaM formats
"""

import argparse
import logging
import sys
from pathlib import Path
from datetime import datetime
import yaml

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from extractors.omop_extractor import OMOPExtractor
from transformers.sdtm_transformer import SDTMTransformer
from loaders.sdtm_loader import SDTMLoader
from validators.sdtm_validator import SDTMValidator
from utils.logger import setup_logger
from utils.config_loader import ConfigLoader


class OMOPtoCDISCETL:
    """Main ETL orchestrator class"""
    
    def __init__(self, config_path: str):
        """
        Initialize ETL with configuration
        
        Args:
            config_path: Path to configuration file
        """
        self.config = ConfigLoader.load_config(config_path)
        self.logger = setup_logger('OMOP_CDISC_ETL', self.config.get('log_level', 'INFO'))
        
        # Initialize components
        self.extractor = OMOPExtractor(self.config['omop_database'])
        self.transformer = SDTMTransformer(self.config['mappings'])
        self.loader = SDTMLoader(self.config['output'])
        self.validator = SDTMValidator(self.config['validation'])
        
        self.logger.info("ETL Initialized successfully")
    
    def run_full_pipeline(self):
        """Execute complete ETL pipeline"""
        self.logger.info("=" * 80)
        self.logger.info("Starting OMOP to CDISC ETL Pipeline")
        self.logger.info("=" * 80)
        
        start_time = datetime.now()
        
        try:
            # Extract data from OMOP
            self.logger.info("Phase 1: Extracting data from OMOP-CDM...")
            omop_data = self.extractor.extract_all()
            self.logger.info(f"Extracted {len(omop_data)} OMOP tables")
            
            # Transform to SDTM
            self.logger.info("Phase 2: Transforming to SDTM domains...")
            sdtm_domains = self.transformer.transform_all(omop_data)
            self.logger.info(f"Generated {len(sdtm_domains)} SDTM domains")
            
            # Load SDTM datasets
            self.logger.info("Phase 3: Loading SDTM datasets...")
            output_paths = self.loader.load_all(sdtm_domains)
            self.logger.info(f"Loaded {len(output_paths)} SDTM datasets")
            
            # Validate SDTM
            self.logger.info("Phase 4: Validating SDTM datasets...")
            validation_results = self.validator.validate_all(sdtm_domains)
            
            # Report results
            self._report_results(validation_results, output_paths, start_time)
            
            return True
            
        except Exception as e:
            self.logger.error(f"ETL Pipeline failed: {str(e)}", exc_info=True)
            return False
    
    def run_domain_specific(self, domains: list):
        """
        Execute ETL for specific SDTM domains
        
        Args:
            domains: List of SDTM domain codes (e.g., ['DM', 'VS', 'LB'])
        """
        self.logger.info(f"Running ETL for domains: {', '.join(domains)}")
        
        start_time = datetime.now()
        results = {}
        
        for domain in domains:
            try:
                self.logger.info(f"Processing domain: {domain}")
                
                # Extract relevant OMOP data
                omop_data = self.extractor.extract_for_domain(domain)
                
                # Transform to SDTM
                sdtm_data = self.transformer.transform_domain(domain, omop_data)
                
                # Load
                output_path = self.loader.load_domain(domain, sdtm_data)
                
                # Validate
                validation = self.validator.validate_domain(domain, sdtm_data)
                
                results[domain] = {
                    'status': 'success',
                    'output': output_path,
                    'validation': validation
                }
                
            except Exception as e:
                self.logger.error(f"Failed to process domain {domain}: {str(e)}")
                results[domain] = {
                    'status': 'failed',
                    'error': str(e)
                }
        
        self._report_domain_results(results, start_time)
        
        return results
    
    def _report_results(self, validation_results, output_paths, start_time):
        """Generate and log execution report"""
        duration = (datetime.now() - start_time).total_seconds()
        
        self.logger.info("=" * 80)
        self.logger.info("ETL EXECUTION SUMMARY")
        self.logger.info("=" * 80)
        self.logger.info(f"Execution time: {duration:.2f} seconds")
        self.logger.info(f"Output location: {self.config['output']['base_path']}")
        
        # Validation summary
        total_issues = sum(len(v.get('issues', [])) for v in validation_results.values())
        
        if total_issues == 0:
            self.logger.info("✓ All validations passed")
        else:
            self.logger.warning(f"⚠ {total_issues} validation issues found")
            for domain, results in validation_results.items():
                if results.get('issues'):
                    self.logger.warning(f"  {domain}: {len(results['issues'])} issues")
        
        # File summary
        self.logger.info("\nGenerated files:")
        for domain, path in output_paths.items():
            self.logger.info(f"  {domain}: {path}")
        
        self.logger.info("=" * 80)
    
    def _report_domain_results(self, results, start_time):
        """Report domain-specific execution results"""
        duration = (datetime.now() - start_time).total_seconds()
        
        self.logger.info("=" * 80)
        self.logger.info("DOMAIN EXECUTION SUMMARY")
        self.logger.info("=" * 80)
        self.logger.info(f"Execution time: {duration:.2f} seconds")
        
        success_count = sum(1 for r in results.values() if r['status'] == 'success')
        self.logger.info(f"Successfully processed: {success_count}/{len(results)} domains")
        
        for domain, result in results.items():
            if result['status'] == 'success':
                self.logger.info(f"✓ {domain}: {result['output']}")
            else:
                self.logger.error(f"✗ {domain}: {result['error']}")
        
        self.logger.info("=" * 80)


def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description='OMOP-CDM 5.4 to CDISC SDTM/ADaM ETL Pipeline'
    )
    
    parser.add_argument(
        '--config',
        type=str,
        default='config/study_config.yaml',
        help='Path to configuration file'
    )
    
    parser.add_argument(
        '--domains',
        type=str,
        help='Comma-separated list of SDTM domains to process (e.g., DM,VS,LB)'
    )
    
    parser.add_argument(
        '--validate-only',
        action='store_true',
        help='Only run validation on existing output'
    )
    
    parser.add_argument(
        '--log-level',
        type=str,
        default='INFO',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        help='Logging level'
    )
    
    return parser.parse_args()


def main():
    """Main entry point"""
    args = parse_arguments()
    
    try:
        # Initialize ETL
        etl = OMOPtoCDISCETL(args.config)
        
        # Set log level if specified
        if args.log_level:
            logging.getLogger().setLevel(args.log_level)
        
        # Run validation only
        if args.validate_only:
            etl.logger.info("Running validation only...")
            # TODO: Implement validation-only mode
            return
        
        # Run domain-specific ETL
        if args.domains:
            domain_list = [d.strip().upper() for d in args.domains.split(',')]
            success = etl.run_domain_specific(domain_list)
        else:
            # Run full pipeline
            success = etl.run_full_pipeline()
        
        # Exit with appropriate code
        sys.exit(0 if success else 1)
        
    except Exception as e:
        logging.error(f"Fatal error: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
