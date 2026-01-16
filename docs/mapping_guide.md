# OMOP-CDM to CDISC Mapping Guide

## Overview

This document provides detailed mapping specifications for converting data from OMOP Common Data Model (CDM) version 5.4 to CDISC SDTM and ADaM standards.

## Key Challenges

### 1. Conceptual Differences

**OMOP-CDM:**
- Designed for observational research and real-world data
- Flexible structure supporting various healthcare settings
- Event-driven model (conditions, procedures, drugs occur at points in time)
- Optimized for longitudinal patient data
- Uses standard vocabularies (SNOMED, LOINC, RxNorm)

**CDISC SDTM/ADaM:**
- Designed for clinical trials
- Structured around protocol-defined visits and assessments
- Requires study arms, randomization, and controlled interventions
- Uses CDISC Controlled Terminology
- Fixed domain structure

### 2. Data Availability Gaps

OMOP typically lacks:
- Randomization information
- Study arm assignments
- Protocol deviations
- Informed consent dates
- CRF page numbers
- Query/audit trails

### 3. Terminology Mapping

Requires translation between:
- SNOMED → MedDRA (for conditions)
- RxNorm → WHO Drug (for medications)
- LOINC → CDISC LAB codes (for tests)
- OMOP units → UCUM (for measurements)

## Domain-Specific Mappings

### Demographics (DM)

| SDTM Variable | OMOP Source | Mapping Logic | Notes |
|--------------|-------------|---------------|-------|
| STUDYID | Configuration | Study identifier from config | Required |
| DOMAIN | Constant | "DM" | Required |
| USUBJID | person.person_id | STUDYID-SITEID-person_id | Required, unique |
| SUBJID | person.person_id | Convert to string | Required |
| RFSTDTC | observation_period.start_date | MIN start date per person | Reference start |
| RFENDTC | observation_period.end_date | MAX end date per person | Reference end |
| SITEID | care_site_id | Map care_site to site code | May need external mapping |
| AGE | person.year_of_birth | Calculate age at reference date | Required |
| AGEU | Constant | "YEARS" | Standard unit |
| SEX | person.gender_concept_id | Map: 8507→M, 8532→F, 8551→U | Required |
| RACE | person.race_concept_id | Map to CDISC CT race values | See race mapping |
| ETHNIC | person.ethnicity_concept_id | Map to CDISC ethnicity | HISPANIC/NOT HISPANIC |
| ARMCD | External data | Arm code | Usually not in OMOP |
| ARM | External data | Arm description | Usually not in OMOP |
| COUNTRY | location.country_concept_id | ISO 3166-3 country code | From location join |
| DTHFL | death.person_id | "Y" if in death table | Death flag |
| DTHDTC | death.death_date | ISO 8601 format | Death date |

**Special Considerations:**
- Birth date in OMOP may be partial (year only, or year-month)
- SDTM allows partial dates in ISO 8601 format
- Age calculation needs reference date from study config

**SQL Example:**
```sql
SELECT 
    p.person_id,
    p.gender_concept_id,
    p.year_of_birth,
    p.month_of_birth,
    p.day_of_birth,
    p.race_concept_id,
    p.ethnicity_concept_id,
    MIN(op.observation_period_start_date) as first_observation,
    MAX(op.observation_period_end_date) as last_observation,
    d.death_date
FROM person p
LEFT JOIN observation_period op ON p.person_id = op.person_id
LEFT JOIN death d ON p.person_id = d.person_id
GROUP BY p.person_id;
```

### Medical History (MH)

| SDTM Variable | OMOP Source | Mapping Logic | Notes |
|--------------|-------------|---------------|-------|
| STUDYID | Configuration | Study identifier | Required |
| DOMAIN | Constant | "MH" | Required |
| USUBJID | person_id | Match DM.USUBJID | Required |
| MHSEQ | Sequential | Unique per subject | Required |
| MHTERM | condition_occurrence.condition_source_value | Verbatim term | As reported |
| MHDECOD | condition_occurrence.condition_concept_id | Standard term (SNOMED) | Standardized |
| MHCAT | condition_type_concept_id | "GENERAL" or specific category | Categorization |
| MHSTDTC | condition_start_date | ISO 8601 format | Onset date |
| MHENDTC | condition_end_date | ISO 8601 format | Resolution date |
| MHENRF | condition_end_date | "ONGOING" if null | Ongoing flag |

**Terminology Mapping:**
- SNOMED CT codes need mapping to MedDRA preferred terms
- Use concept_relationship table for mappings
- OMOP condition_type_concept_id indicates source (EHR, claim, registry)

**Inclusion Criteria:**
- Conditions starting before study enrollment (RFSTDTC)
- Exclude conditions that are adverse events (start after RFSTDTC)
- Consider chronic conditions vs acute events

**SQL Example:**
```sql
SELECT 
    co.person_id,
    co.condition_occurrence_id,
    co.condition_concept_id,
    c.concept_name as condition_name,
    co.condition_source_value,
    co.condition_start_date,
    co.condition_end_date,
    co.condition_type_concept_id
FROM condition_occurrence co
JOIN concept c ON co.condition_concept_id = c.concept_id
WHERE co.condition_start_date < (SELECT MIN(observation_period_start_date) 
                                   FROM observation_period 
                                   WHERE person_id = co.person_id)
ORDER BY co.person_id, co.condition_start_date;
```

### Laboratory Results (LB)

| SDTM Variable | OMOP Source | Mapping Logic | Notes |
|--------------|-------------|---------------|-------|
| STUDYID | Configuration | Study identifier | Required |
| DOMAIN | Constant | "LB" | Required |
| USUBJID | person_id | Match DM.USUBJID | Required |
| LBSEQ | Sequential | Unique per subject | Required |
| LBTESTCD | measurement.measurement_concept_id | Short code (e.g., "GLUC") | Standardized |
| LBTEST | measurement.measurement_concept_id | Full test name | Descriptive |
| LBCAT | measurement_type_concept_id | "HEMATOLOGY", "CHEMISTRY" | Category |
| LBORRES | measurement.value_as_number | Original result | As measured |
| LBORRESU | measurement.unit_concept_id | Original unit | As measured |
| LBSTRESC | measurement.value_as_number | Standardized result | May include operator |
| LBSTRESN | measurement.value_as_number | Numeric result | For analysis |
| LBSTRESU | measurement.unit_concept_id | UCUM unit | Standardized |
| LBSTNRLO | measurement.range_low | Normal range low | Reference |
| LBSTNRHI | measurement.range_high | Normal range high | Reference |
| LBNRIND | Derived | "LOW", "NORMAL", "HIGH" | Clinical significance |
| LBSPEC | specimen.specimen_concept_id | "SERUM", "PLASMA", "URINE" | Specimen type |
| LBLOINC | measurement.measurement_concept_id | LOINC code if available | Supplemental |

**Special Considerations:**
- Filter measurement table by measurement_type for lab tests
- LOINC vocabulary preferred for standardization
- Unit conversion to UCUM may be required
- Operator concepts (<, >, >=, <=) need special handling
- Reference ranges may vary by lab, age, sex

**Categorization Logic:**
```python
def categorize_lab_test(test_name, loinc_code):
    chemistry_tests = ['GLUCOSE', 'SODIUM', 'POTASSIUM', 'CREATININE', 'BUN', 'ALT', 'AST']
    hematology_tests = ['WBC', 'RBC', 'HEMOGLOBIN', 'HEMATOCRIT', 'PLATELET']
    coagulation_tests = ['PT', 'PTT', 'INR']
    
    if any(x in test_name.upper() for x in chemistry_tests):
        return 'CHEMISTRY'
    elif any(x in test_name.upper() for x in hematology_tests):
        return 'HEMATOLOGY'
    elif any(x in test_name.upper() for x in coagulation_tests):
        return 'COAGULATION'
    elif 'URINE' in test_name.upper():
        return 'URINALYSIS'
    else:
        return 'CHEMISTRY'  # default
```

### Vital Signs (VS)

| SDTM Variable | OMOP Source | Mapping Logic | Notes |
|--------------|-------------|---------------|-------|
| STUDYID | Configuration | Study identifier | Required |
| DOMAIN | Constant | "VS" | Required |
| USUBJID | person_id | Match DM.USUBJID | Required |
| VSSEQ | Sequential | Unique per subject | Required |
| VSTESTCD | measurement.measurement_concept_id | "SYSBP", "DIABP", "PULSE" | Standard codes |
| VSTEST | measurement.measurement_concept_id | Full test name | Descriptive |
| VSPOS | measurement.qualifier_concept_id | "SITTING", "STANDING", "SUPINE" | Position |
| VSORRES | measurement.value_as_number | Original result | As measured |
| VSORRESU | measurement.unit_concept_id | Original unit | As measured |
| VSSTRESC | measurement.value_as_number | Standardized result | Character |
| VSSTRESN | measurement.value_as_number | Numeric result | For analysis |
| VSSTRESU | measurement.unit_concept_id | Standard unit | UCUM |
| VSLOC | measurement.anatomic_site_concept_id | "ARM", "WRIST" | Anatomic location |

**Common Vital Signs Mappings:**

| Test | OMOP Concept | VSTESTCD | Unit |
|------|--------------|----------|------|
| Systolic BP | 3004249 | SYSBP | mmHg |
| Diastolic BP | 3012888 | DIABP | mmHg |
| Heart Rate | 3027018 | PULSE | beats/min |
| Temperature | 3020891 | TEMP | C or F |
| Respiratory Rate | 3024171 | RESP | breaths/min |
| Weight | 3025315 | WEIGHT | kg |
| Height | 3036277 | HEIGHT | cm |
| BMI | 3038553 | BMI | kg/m2 |

### Concomitant Medications (CM)

| SDTM Variable | OMOP Source | Mapping Logic | Notes |
|--------------|-------------|---------------|-------|
| STUDYID | Configuration | Study identifier | Required |
| DOMAIN | Constant | "CM" | Required |
| USUBJID | person_id | Match DM.USUBJID | Required |
| CMSEQ | Sequential | Unique per subject | Required |
| CMTRT | drug_exposure.drug_source_value | Verbatim medication name | As reported |
| CMDECOD | drug_exposure.drug_concept_id | Generic name (RxNorm) | Standardized |
| CMCAT | drug_type_concept_id | "GENERAL CONMED" | Category |
| CMINDC | condition_occurrence | Indication if available | From linked condition |
| CMROUTE | drug_exposure.route_concept_id | "ORAL", "IV", "IM", etc. | Route of admin |
| CMDOSE | drug_exposure.quantity | Dose amount | Numeric |
| CMDOSU | drug_exposure.dose_unit_concept_id | Dose unit | "mg", "mL", etc. |
| CMDOSFRQ | drug_exposure.sig | Frequency | "QD", "BID", etc. |
| CMSTDTC | drug_exposure.drug_exposure_start_date | ISO 8601 | Start date |
| CMENDTC | drug_exposure.drug_exposure_end_date | ISO 8601 | End date |
| CMENRF | Derived | "ONGOING" if end is null | Ongoing flag |

**Concomitant Medication Rules:**
- Include medications taken before or during study
- Exclude study medications (move to EX domain)
- Consider temporal relationship to study period
- May include medications with ongoing status

**SQL Example:**
```sql
SELECT 
    de.person_id,
    de.drug_exposure_id,
    de.drug_concept_id,
    c.concept_name as drug_name,
    de.drug_source_value,
    de.drug_exposure_start_date,
    de.drug_exposure_end_date,
    de.route_concept_id,
    r.concept_name as route,
    de.quantity,
    de.days_supply,
    de.sig
FROM drug_exposure de
JOIN concept c ON de.drug_concept_id = c.concept_id
LEFT JOIN concept r ON de.route_concept_id = r.concept_id
WHERE de.drug_concept_id NOT IN (SELECT study_drug_concept_id 
                                   FROM study_drugs)
ORDER BY de.person_id, de.drug_exposure_start_date;
```

### Exposure (EX) - Study Treatment

| SDTM Variable | OMOP Source | Mapping Logic | Notes |
|--------------|-------------|---------------|-------|
| STUDYID | Configuration | Study identifier | Required |
| DOMAIN | Constant | "EX" | Required |
| USUBJID | person_id | Match DM.USUBJID | Required |
| EXSEQ | Sequential | Unique per subject | Required |
| EXTRT | drug_exposure.drug_concept_id | Study treatment name | Standardized |
| EXDOSE | drug_exposure.quantity | Dose amount | Numeric |
| EXDOSU | drug_exposure.dose_unit_concept_id | Dose unit | Standardized |
| EXDOSFRM | drug_exposure.drug_type_concept_id | "TABLET", "INJECTION" | Dose form |
| EXDOSFRQ | drug_exposure.sig | "QD", "BID", "TID" | Frequency |
| EXROUTE | drug_exposure.route_concept_id | Route of administration | CDISC CT |
| EXSTDTC | drug_exposure.drug_exposure_start_date | ISO 8601 | Start date/time |
| EXENDTC | drug_exposure.drug_exposure_end_date | ISO 8601 | End date/time |

**Study Drug Identification:**
- Requires configuration to identify study drugs
- Filter drug_exposure by specific drug_concept_ids
- May need to derive from protocol or external data

### Adverse Events (AE)

| SDTM Variable | OMOP Source | Mapping Logic | Notes |
|--------------|-------------|---------------|-------|
| STUDYID | Configuration | Study identifier | Required |
| DOMAIN | Constant | "AE" | Required |
| USUBJID | person_id | Match DM.USUBJID | Required |
| AESEQ | Sequential | Unique per subject | Required |
| AETERM | condition_occurrence.condition_source_value | Verbatim AE term | As reported |
| AEDECOD | condition_occurrence.condition_concept_id | MedDRA Preferred Term | Standardized |
| AELLT | Mapped from SNOMED | MedDRA LLT | Lower level term |
| AELLTCD | Mapped from SNOMED | MedDRA LLT code | Numeric code |
| AEPTCD | Mapped from SNOMED | MedDRA PT code | Numeric code |
| AEHLT | Mapped from SNOMED | MedDRA HLT | High level term |
| AEHLTCD | Mapped from SNOMED | MedDRA HLT code | Numeric code |
| AEHLGT | Mapped from SNOMED | MedDRA HLGT | High level group term |
| AESOC | Mapped from SNOMED | MedDRA SOC | System organ class |
| AESEV | observation.value_as_concept_id | "MILD", "MODERATE", "SEVERE" | Severity |
| AESER | observation.value_as_concept_id | "Y" or "N" | Serious flag |
| AEREL | observation.value_as_concept_id | Causality assessment | Related to treatment |
| AEACN | observation.value_as_concept_id | Action taken | "DOSE REDUCED", etc. |
| AEOUT | observation.value_as_concept_id | Outcome | "RECOVERED", etc. |
| AESTDTC | condition_occurrence.condition_start_date | ISO 8601 | Start date |
| AEENDTC | condition_occurrence.condition_end_date | ISO 8601 | End date |
| AEENRF | Derived | "ONGOING" if end null | Ongoing flag |

**AE Identification Rules:**
- Conditions starting after RFSTDTC
- May need additional observation records for AE-specific attributes
- SNOMED to MedDRA mapping required (complex)
- Seriousness criteria may be in separate observations

**Serious AE Criteria (any of):**
- Results in death
- Life-threatening
- Requires hospitalization
- Results in persistent disability
- Congenital anomaly
- Other medically important

## ADaM Datasets

### ADSL (Subject-Level Analysis Dataset)

ADSL is derived primarily from SDTM DM with additional variables from other domains.

**Key Additions to DM:**
- Analysis flags (SAFFL, ITTFL, FASFL, etc.)
- Treatment variables (TRT01P, TRT01A)
- Derived dates (TRTSDT, TRTEDT)
- Baseline characteristics
- Disposition information
- Population flags

**Typical ADSL Structure:**
```
ADSL = 
  DM (base) +
  Treatment variables (from randomization) +
  Analysis populations (from eligibility/exposure) +
  Baseline characteristics (from VS, LB at baseline) +
  Disposition (from DS) +
  Safety flags (from AE summary) +
  Efficacy endpoints (summary from findings)
```

### ADAE (Adverse Events Analysis)

**Derived from:** SDTM AE + ADSL

**Key Variables:**
- All AE variables
- Treatment variables from ADSL
- Analysis flags
- Derived timing (ASTDY, AENDY relative to treatment)
- Worst case flags
- Duration calculations

### ADLB (Laboratory Analysis)

**Derived from:** SDTM LB + ADSL

**Key Variables:**
- All LB variables
- Baseline values (ABLFL, BASE)
- Change from baseline (CHG)
- Percent change (PCHG)
- Shift categories
- Analysis flags (ANL01FL)
- Worst case/post-baseline flags

### ADVS (Vital Signs Analysis)

**Derived from:** SDTM VS + ADSL

**Key Variables:**
- Similar structure to ADLB
- Baseline flags
- Change from baseline
- Analysis flags

## Cross-Domain Considerations

### 1. Subject Identification
- USUBJID must be consistent across all domains
- Format: STUDYID-SITEID-SUBJID
- Use person_id as base for SUBJID

### 2. Visit Mapping
- OMOP visit_occurrence may not align with protocol visits
- Need visit windows or visit mapping table
- Consider unscheduled visits

### 3. Study Day Calculation
- Study day relative to RFSTDTC
- Day 1 is first day of reference period
- Days before are negative (no Day 0)

Formula:
```
If EVENT_DATE >= RFSTDTC: 
    STUDY_DAY = (EVENT_DATE - RFSTDTC) + 1
If EVENT_DATE < RFSTDTC: 
    STUDY_DAY = EVENT_DATE - RFSTDTC
```

### 4. Date/Time Formats
- SDTM uses ISO 8601 format
- Partial dates allowed (YYYY, YYYY-MM, YYYY-MM-DD)
- Include time when available (YYYY-MM-DDTHH:MM:SS)

### 5. Controlled Terminology
- SDTM requires CDISC CT
- OMOP uses standard vocabularies
- Mapping tables needed for conversion

## Implementation Steps

### Phase 1: Infrastructure
1. Set up database connections
2. Configure study parameters
3. Create mapping tables
4. Establish logging and monitoring

### Phase 2: Core Domains
1. Demographics (DM) - foundational
2. Subject visits (SV)
3. Subject elements (SE)

### Phase 3: Events and Findings
1. Medical history (MH)
2. Concomitant medications (CM)
3. Laboratory results (LB)
4. Vital signs (VS)
5. Adverse events (AE)

### Phase 4: Interventions
1. Exposure (EX)
2. Procedures (PR)

### Phase 5: ADaM
1. ADSL creation
2. BDS datasets (ADLB, ADVS)
3. OCCDS datasets (ADAE, ADCM)

### Phase 6: Validation
1. SDTM validation rules
2. ADaM validation rules
3. Cross-domain checks
4. Data quality reports

## Validation Checklist

### SDTM Validation
- [ ] All required variables present
- [ ] Variable naming conventions followed
- [ ] Data types correct
- [ ] Controlled terminology used
- [ ] Date formats valid (ISO 8601)
- [ ] No duplicate records where required unique
- [ ] Cross-domain relationships valid
- [ ] Study day calculations correct

### ADaM Validation
- [ ] One record per subject in ADSL
- [ ] All ADSL subjects present in BDS/OCCDS
- [ ] Baseline flags correctly assigned
- [ ] Analysis flags consistent with populations
- [ ] Derived variables traceable
- [ ] Treatment variables aligned with ADSL

## Known Limitations

1. **Protocol Information**
   - OMOP doesn't capture protocol-specific data
   - Study arms, randomization need external data
   - Visit schedules must be inferred or supplied

2. **Regulatory Requirements**
   - Source documentation may be lacking
   - Audit trails not standard in OMOP
   - Informed consent not captured

3. **Data Granularity**
   - OMOP may aggregate data differently than trials
   - Time precision may vary
   - Some clinical details not captured

4. **Terminology Gaps**
   - Not all OMOP concepts map cleanly to CDISC
   - Manual review may be needed
   - Custom mappings required

## Best Practices

1. **Start with Demographics**
   - Establish USUBJID scheme early
   - Validate person identification
   - Ensure date consistency

2. **Document Assumptions**
   - Keep log of mapping decisions
   - Note data quality issues
   - Track external data sources

3. **Iterative Approach**
   - Build one domain at a time
   - Validate before proceeding
   - Test with small sample first

4. **Maintain Traceability**
   - Link SDTM/ADaM back to OMOP
   - Keep derivation documentation
   - Support data lineage

5. **Quality Checks**
   - Run validation rules continuously
   - Compare distributions with OMOP
   - Check for data loss or duplication

## Resources

- [OMOP CDM Documentation](https://ohdsi.github.io/CommonDataModel/)
- [CDISC SDTM IG](https://www.cdisc.org/standards/foundational/sdtm)
- [CDISC ADaM IG](https://www.cdisc.org/standards/foundational/adam)
- [CDISC Controlled Terminology](https://evs.nci.nih.gov/ftp1/CDISC/)
- [OHDSI Forums](https://forums.ohdsi.org/)
