# Scientific Literature Review: OMOP-CDM to CDISC SDTM/ADaM Conversion

## Overview

This document compiles peer-reviewed research, conference presentations, and technical reports on the conversion between OMOP Common Data Model (CDM) and CDISC standards (SDTM and ADaM). The literature demonstrates both the feasibility and challenges of bidirectional conversion between these important healthcare data standards.

---

## Table of Contents

1. [Key Research Papers](#key-research-papers)
2. [Technical Reports and Presentations](#technical-reports-and-presentations)
3. [OHDSI Working Group Proposals](#ohdsi-working-group-proposals)
4. [Conversion Methodologies](#conversion-methodologies)
5. [Challenges and Limitations](#challenges-and-limitations)
6. [Best Practices and Recommendations](#best-practices-and-recommendations)
7. [Tools and Software](#tools-and-software)
8. [Future Directions](#future-directions)

---

## Key Research Papers

### 1. Converting Clinical Trial Data Between CDISC SDTM and OMOP CDM

**Authors:** Roddy W, et al.  
**Source:** ResearchGate (2018)  
**URL:** https://www.researchgate.net/publication/340416860_Converting_clinical_trial_data_between_CDISC_SDTM_and_OMOP_CDM

**Key Findings:**
- Demonstrates **partial bidirectional conversion** between SDTM and OMOP formats
- Prioritizes **SDTM to OMOP direction** for Real World Evidence integration
- Distinguishes between:
  - **Hard-coded elements** (separate columns like sex in Demographics)
  - **EAV elements** (entity-attribute-value modeled as rows)

**Laboratory Results Mapping:**
- SDTM uses model-hardcoded post-coordinated approach (test_code+sample_source+method) with CDISC terminology codes
- OMOP typically employs LOINC-based pre-coordinated approach for MEASUREMENT_CONCEPT_ID
- Gap: All studies provided LBTESTCD but lacked sample_source element

**Methodology:**
- Used Project Data Sphere clinical trial data
- Provided R transformation code (data not shared per policy)
- Repository contains detailed mapping comments

**Citation:**
```
Roddy W, et al. (2018). Converting clinical trial data between CDISC SDTM and OMOP CDM. 
Available at: https://www.researchgate.net/publication/340416860
```

---

### 2. From OMOP to CDISC SDTM: Successes, Challenges, and Future Opportunities

**Authors:** Anderson W, Kurtycz R, Farid T, Hassan S, Kennon K, Dasher P, Boyce D, Roddy W, Heavner S  
**Year:** 2023  
**Source:** OHDSI Symposium  
**URL:** https://www.ohdsi.org/wp-content/uploads/2023/10/3-AndersonBriefreport-Wes-Anderson.pdf

**Project Objective:**
Map critical data variables from OMOP CDM into CDISC SDTM using ACHILLES and OHDSI ICD-10 code standardized vocabularies

**Implementation:**
- Mapped 21 concepts from pilot dataset to subset of variables and their SDTM counterparts
- Included detailed logic on timing and calculations (e.g., maximum serum creatinine in first 48 hours)
- Successfully mapped all patient records to CDISC SDTM format through IDDO

**Key Challenges Identified:**
- **Terminology Gap:** MedDRA (SDTM) codes have no direct counterpart in OMOP dictionaries SNOMED, LOINC
- **Missing Attributes:** AE severity and causality (SDTM) have no equivalent functionality in OMOP
- **Data Quality:** Mapping partial dates and free text medication entries

**Use Case:**
- COVID-19 EHR data for drug repurposing research
- Longitudinal dataset available in both OMOP (SCCM) and SDTM (IDDO) formats
- Enables comparative analysis between formats

**Future Work:**
- Plan to use Usagi tool for improved mapping
- Expansion beyond COVID-19 to critical care and rare diseases

**Citation:**
```
Anderson W, Kurtycz R, Farid T, Hassan S, Kennon K, Dasher P, Boyce D, Roddy W, Heavner S. (2023). 
From OMOP to CDISC SDTM: Successes, Challenges, and Future Opportunities of using EHR Data for 
Drug Repurposing in COVID-19. OHDSI Symposium.
```

---

### 3. Leveraging the OMOP CDMv5 for CDISC SDTM RCT Data

**Authors:** Ransom J, Allakhverdiiev E, Klebanov G, Singer J, Eitvid K, Ahmed R, Rusli E, Shilnikova A  
**Affiliation:** SHYFT (Medidata), Odysseus Data Services  
**Source:** OHDSI Poster  
**URL:** https://www.ohdsi.org/web/wiki/lib/exe/fetch.php?media=projects:workgroups:shyft-ohdsi-poster.pdf

**Conversion Approach:**
RCT data in CDISC SDTM format generates high fidelity data but unable to fully adhere to OMOP CDM v5 vocabulary specifications

**Lessons Learned:**

1. **Table Aggregation:**
   - Aggregating similar tables to EV, FD, or IV parent tables (e.g., AE, MH, DS all rolled up to EV)

2. **Custom Concepts:**
   - Creating custom concepts for investigational events (e.g., new drugs without RxNorm codes)
   - Creating custom concepts for Survey/PRO data (may warrant new OMOP CDM tables)

3. **Vocabulary Mapping:**
   - Combining expert human review, medical thesaurus, and NLP of trial descriptions for optimal vocabulary mapping

4. **Visit Parsing:**
   - Parsing actual visits from patient and family medical history surveys to create trusted observation periods

**SDTM to OMOP Mapping Strategy:**
Used three parent classes (Events, Findings, Interventions) to simplify conversion and reduce data duplication

**Relationship Preservation:**
- Used OMOP FACT_RELATIONSHIP table for SDTM data record relationships
- Captured both independent and dependent relationships

**Results:**
- Overall 99.99% conversion mapping statistics to CDM target tables
- Rapid comparisons between Alzheimer's RCT data and RWD showed high similarity

**Citation:**
```
Ransom J, et al. (2018). Leveraging the OMOP CDMv5 for CDISC SDTM RCT Data. 
OHDSI Community Poster Presentation.
```

---

### 4. Pathways for Advanced Transformation of CDISC SDTM Data Sets into OMOP CDM

**Author:** Kallfelz M  
**Year:** 2020  
**Source:** OHDSI Symposium  
**URL:** https://www.ohdsi.org/wp-content/uploads/2020/10/Michael-Kallfelz-Kallfelz_Pathways_SDTM-OMOP_presentation.pdf

**Challenge:**
Convert rare-disease drug registry data from CDISC SDTM to OMOP CDM

**Use Case:**
- Merged 2 Pulmonary Hypertension datasets: OrPHeUS and OPUS
- Real-world registry data in SDTM format

**Key Challenges Identified:**

1. **OMOP CDM Constraints:**
   - Record dates must be complete and consistent with correct/logical sequence

2. **Complex Mapping:**
   - Extraction of information from multiple sources or source tables for adverse events
   - Adverse event terms mapping complexity

3. **Relationship Building:**
   - Building relationships for cause of adverse event, adverse event, outcome of adverse event

**Exclusion Criteria Applied:**
- Entire date or year missing from registry record for important clinical events
- Duplicate patients
- Did not meet original registry inclusion criteria

**Citation:**
```
Kallfelz M. (2020). Pathways for advanced transformation of CDISC SDTM data sets into OMOP CDM. 
OHDSI Symposium Presentation.
```

---

### 5. Extract, Transform, Load Framework for Conversion to OMOP

**Authors:** Multiple (Clinical AI group)  
**Journal:** PLOS One  
**Publication Date:** April 11, 2022  
**URL:** https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0266911

**Objective:**
Develop ETL framework for conversion of health databases to OMOP CDM that supports transparency of mapping process, readability, refactoring, and maintainability

**Methodology:**
- Metadata-driven ETL framework generic across source datasets
- Developed Data Manipulation Language (DML) organizing SQL snippets in YAML
- Column-by-column mapping approach

**Tools:**
- White Rabbit helps explore and understand source database, Rabbit in a Hat visually documents mapping from source to OMOP
- Web application at https://www.omop.link for YAML editing and ETL script generation

**Limitations of Existing Tools:**
- Graphical approach becomes visually cumbersome with large number of tables and columns
- Complex mapping logic involving multiple source tables causes visual clutter

**Citation:**
```
Multiple authors. (2022). Extract, transform, load framework for the conversion of health databases 
to OMOP CDM. PLOS One. DOI: 10.1371/journal.pone.0266911
```

---

### 6. Conversion of CPRD AURUM Data into OMOP Common Data Model

**Authors:** Multiple  
**Journal:** ScienceDirect  
**Publication Date:** November 10, 2023  
**URL:** https://www.sciencedirect.com/science/article/pii/S2352914823002538

**Study Focus:**
Convert UK Clinical Practice Research Datalink (CPRD) AURUM data to OMOP CDM

**Conversion Methods:**

1. **Direct Mapping:**
   - Used when CPRD files had comparable tables in OMOP CDM: Patient to Person, Staff to Provider, Drug Issue to Drug Exposure, Practice to Care Site

2. **Indirect Mapping:**
   - For CPRD Observation file, domain of each data row used to assign data to proper OMOP tables by converting source values to standard concepts

**Results:**
- 60.2% (46,413 of 77,149) of source concepts were also standard concepts
- Drug Exposure table had fewest source values in standard form: only 4.7% (1433 of 30,194)
- Only 2.00% of all data rows excluded as they did not have clear fit in CDM

**Outcomes:**
- Populated 12 OMOP tables with 20,240,453,339 rows
- Measurement table was largest
- Successfully used existing OHDSI tools with converted data

**Citation:**
```
Multiple authors. (2023). Conversion of CPRD AURUM data into the OMOP common data model. 
ScienceDirect. DOI: 10.1016/j.imu.2023.101346
```

---

### 7. Harmonizing Norwegian Registries onto OMOP Common Data Model

**Authors:** Multiple  
**Journal:** ScienceDirect  
**Publication Date:** August 14, 2024  
**URL:** https://www.sciencedirect.com/science/article/pii/S138650562400265X

**Project Scope:**
Norwegian health registries (2018-2021) covering pregnancy and COVID-19 research

**Data Sources:**
Six registries including birth registrations, primary/secondary care events, vaccinations, communicable disease notifications

**Results:**
- Mapped 1.5 billion rows of data of 5,673,845 individuals with 804,277 pregnancies
- Identified 382,516 positive tests for COVID-19 in 380,794 patients

**Custom Concepts:**
- Mapped 237 non-standard codes to standard concepts and introduced 38 custom concepts to accommodate pregnancy-related terminologies

**Quality:**
- 3,700/3,705 (99.8%) checks passed
- Failed checks explained by data nature and represented small record numbers

**Value:**
Norwegian registry data in OMOP format provides valuable source for federated COVID-19 pregnancy research

**Citation:**
```
Multiple authors. (2024). Harmonizing Norwegian registries onto OMOP common data model: 
Mapping challenges and opportunities for pregnancy and COVID-19 research. 
International Journal of Medical Informatics. DOI: 10.1016/j.ijmedinf.2024.105653
```

---

## Technical Reports and Presentations

### 8. Usage of OMOP-CDM along with CDISC in Clinical Trials

**Authors:** Rutkowski MA (Merck), Shiralkar P (Sumptuous Data Sciences)  
**Year:** 2024  
**Conference:** PHUSE US Connect  
**URL:** https://phuse.s3.eu-central-1.amazonaws.com/Archive/2024/Connect/US/Bethesda/PRE_RE02.pdf

**Focus:**
Challenges and opportunities of using both standards in clinical trials

**Key Points:**
- Discusses practical implementation challenges
- Presents industry perspectives on dual standard usage
- Addresses regulatory considerations

**Citation:**
```
Rutkowski MA, Shiralkar P. (2024). Usage of OMOP-CDM along with CDISC in Clinical Trials: 
Challenges and Opportunities. PHUSE US Connect, Bethesda.
```

---

### 9. Harmonization and Interoperability between OMOP CDM and CDISC-SDTM

**Authors:** Multiple  
**Year:** 2024  
**Conference:** PHUSE EU Connect  
**URL:** https://phuse.s3.eu-central-1.amazonaws.com/Archive/2024/Connect/EU/Strasbourg/PRE_RE01.pdf

**Comparison Summary:**

| Aspect | CDISC-SDTM | OMOP-CDM |
|--------|------------|----------|
| **Purpose** | Standardize clinical trial data | Standardize observational healthcare data |
| **Structure** | Organized into domains (DM, AE, LB, etc.) | Entities with relationships (patients, observations, conditions) |
| **Data Elements** | Predefined standardized variables | Flexible with standard vocabularies |
| **Use Case** | Regulatory submissions | Real-world evidence, multi-site research |

**Interoperability Challenges:**
- Similar to submission of traditional clinical trials requires data curation, mapping, transformation, traceability
- Multiple standards require two sets of tools and processes
- Difficult to analyze RCT data and RWD together

**Mapping Challenges:**
- Partial dates mapping
- Free text medication entries
- Custom concept creation needed for some attributes

**Citation:**
```
Multiple authors. (2024). Harmonization and Interoperability between OMOP CDM and CDISC-SDTM. 
PHUSE EU Connect, Strasbourg.
```

---

### 10. CDISC, FHIR, OMOP, or Hybrid Model

**Authors:** Multiple  
**Year:** 2024  
**Conference:** PHUSE US Connect  
**URL:** https://www.lexjansen.com/phuse-us/2024/re/PAP_RE03.pdf

**Analysis:**
Comprehensive comparison of standards for future regulatory submissions

**Key Findings:**
- OMOP's relational database model means data can be easily extracted into multiple different output formats, and mappings from OMOP to CDISC SDTM have been performed
- Use of OMOP CDM for FDA submissions would represent big change to current regulatory process tuned for CDISC SDTM and ADaM

**Pros and Cons:**

**OMOP Strengths:**
- Emphasis on semantic interoperability, incorporating standardized terminologies, promotes consistency and accuracy
- Designed for observational data and real-world clinical practices
- Strong community and tool ecosystem

**OMOP Challenges:**
- Adoption would require substantial resources in terms of time and expertise
- Underlying assumptions for semantic interoperability need validation
- May need different approaches for different therapeutic areas

**Hybrid Approach Proposal:**
- RCT data submitted using SDTM standard, EHR and claims data using FHIR standard, registry and observational studies using OMOP standards
- Allows data submission in format optimized for each type

**ADaM Consideration:**
- Currently considering only CDISC ADaM standard for submitting analysis data as neither FHIR nor OMOP have current standard for analysis data

**Citation:**
```
Multiple authors. (2024). CDISC, FHIR, OMOP, or Hybrid Model. 
PHUSE US Connect 2024, Paper RE03.
```

---

### 11. From Source to Submission: Getting the Best of Multiple Standards

**Authors:** Multiple  
**Year:** 2024  
**Conference:** PHUSE  
**URL:** https://www.lexjansen.com/phuse/2024/ds/PAP_DS04.pdf

**Proposal:**
Using OMOP as intermediary standard (OMOP+) for RWD to SDTM conversion

**Rationale:**
- OMOP Common Data Model serves this purpose well as it includes source traceability variables and standardized mapping of concepts
- Add custom variables to OMOP standard to allow full end-to-end traceability and seamless mapping to SDTM

**Process Flow:**
```
RWD Sources → OMOP+ (intermediary) → SDTM → ADaM
```

**Benefits:**
- Standardized essential intermediary stage
- Full end-to-end traceability
- Seamless mapping to SDTM
- Fit-for-purpose assessments before full transformation

**Vocabulary Considerations:**
| Domain | Clinical Trials | Real-World Data |
|--------|----------------|-----------------|
| Conditions | MedDRA | SNOMED |
| Medications | WHODrug | RxNorm |
| Assessments | CDISC | LOINC |

**Citation:**
```
Multiple authors. (2024). From Source to Submission: Getting the Best of Multiple Standards. 
PHUSE 2024, Paper DS04.
```

---

### 12. RWD (OMOP) to SDTM (CDISC): A Primer for Your ETL Journey

**Year:** 2022  
**Conference:** PharmaSUG  
**URL:** https://www.lexjansen.com/pharmasug/2022/RW/PharmaSUG-2022-RW-160.pdf

**Focus:**
Practical guide for ETL implementation from OMOP to SDTM

**Target Audience:**
- Data engineers beginning OMOP to SDTM conversion
- Organizations planning to use RWD for regulatory submissions

**Coverage:**
- ETL architecture considerations
- Common pitfalls and solutions
- Best practices learned from implementations

**Citation:**
```
Multiple authors. (2022). RWD (OMOP) to SDTM (CDISC): A primer for your ETL journey. 
PharmaSUG 2022, Paper RW-160.
```

---

## OHDSI Working Group Proposals

### 13. Clinical Trial Data Conventions for OMOP CDM

**Source:** OHDSI GitHub Issue #358  
**Year:** 2020-2022  
**URL:** https://github.com/OHDSI/CommonDataModel/issues/358

**Proposal Overview:**
Clinical Trials Working Group proposes conventions for OMOP CDM and Standardized Vocabularies to capture clinical trial specific data

**Use Case:**
Conversion of clinical trial data in CDISC SDTM format to OMOP, with view to allowing trial planning optimization

**Rationale:**
- SDTM is required by FDA and PMDA, preferred by China NMPA, and accepted by EMA
- Advocate minimum changes to OMOP CDM and Standardized Vocabularies to minimize impact on OHDSI tools like Atlas

**Eight Main Topics:**
1. New concepts and modifiers needed
2. Clinical trial-specific data elements
3. Adverse event handling
4. Treatment arm information
5. Randomization data
6. Visit scheduling
7. Protocol deviations
8. Study drug identification

**Status:**
- Necessary fields listed in proposal have been added in v5.4 and oncology extension is now in v5.4

**Community Interest:**
Multiple organizations expressed interest in contributing to SDTM→OMOP mapping work

**Citation:**
```
OHDSI Community. (2020-2022). Proposal: Clinical trial data conventions for OMOP CDM. 
GitHub Issue #358. https://github.com/OHDSI/CommonDataModel/issues/358
```

---

## Conversion Methodologies

### Core Conversion Strategies

Based on the literature, several conversion methodologies have emerged:

#### 1. Direct Table Mapping

**Best for:** Simple one-to-one relationships
**Examples:**
- PERSON → DM (Demographics)
- VISIT_OCCURRENCE → SV (Subject Visits)
- DRUG_EXPOSURE → CM/EX (Medications/Exposure)

**Process:**
1. Map primary keys
2. Transform variable names
3. Convert values using terminology mappings
4. Apply formatting rules (dates, units)

#### 2. Domain-Based Routing

**Best for:** OMOP tables with multiple SDTM destinations
**Example:** MEASUREMENT table can map to:
- LB (Laboratory) - based on measurement type
- VS (Vital Signs) - based on measurement type
- EG (ECG) - based on measurement type

**Process:**
1. Identify domain from OMOP concept
2. Route to appropriate SDTM domain
3. Apply domain-specific transformations

#### 3. Aggregation Approach

**Best for:** SDTM to OMOP conversion
**Strategy:** Aggregate similar SDTM domains to OMOP parent tables

**Examples:**
- AE, MH, DS → EVENT_OCCURRENCE
- LB, VS, EG → MEASUREMENT
- CM, EX → DRUG_EXPOSURE

#### 4. Relationship Preservation

**Challenge:** Maintaining inter-record relationships
**Solution:** Use OMOP FACT_RELATIONSHIP table

**Types of Relationships:**
- Independent: Concomitant medication treating adverse event
- Dependent: Comments associated with parent record
- Temporal: Sequence of related events

---

## Challenges and Limitations

### 1. Vocabulary Mapping Challenges

#### Terminology Gaps

**Challenge:** Different vocabularies between standards
| OMOP Standard | CDISC Standard | Gap Description |
|--------------|----------------|-----------------|
| SNOMED-CT | MedDRA | No direct 1:1 mapping for conditions |
| RxNorm | WHODrug | Different drug coding systems |
| LOINC | CDISC LAB | Different granularity levels |
| UCUM | CDISC Units | Some units not standardized |

**Solutions:**
1. Create mapping tables between vocabularies
2. Use OHDSI vocabulary relationships
3. Develop custom concepts when needed
4. Employ NLP for free-text medications

#### Pre-coordination vs Post-coordination

**OMOP Approach:** Pre-coordinated codes
- Single LOINC code encompasses test + specimen + method
- Example: `2345-7` = Glucose [Mass/volume] in Serum or Plasma

**SDTM Approach:** Post-coordinated components
- Separate elements: LBTESTCD + LBSPEC + LBMETHOD
- Example: GLUC + SERUM + ENZYMATIC

**Impact:** Requires decomposition or composition during conversion

---

### 2. Data Structure Differences

#### Clinical Trial vs Real-World Data

**SDTM Assumptions:**
- Protocol-defined visits
- Controlled intervention
- Randomization
- Informed consent date
- CRF page numbers

**OMOP Assumptions:**
- Routine healthcare visits
- Observational data
- No treatment assignment
- Observation period start/end
- Natural clinical flow

**Conversion Impact:**
- Visit mapping requires windowing or inference
- Treatment arms may not exist in OMOP
- Baseline determination differs
- Reference dates need definition

---

### 3. Missing Data Elements

#### OMOP → SDTM Gaps

**Clinical Trial Elements Not in OMOP:**
- Randomization date and arm
- Protocol number and version
- Study site information
- Informed consent date
- Screening failure information
- Protocol deviations
- Query resolution

**Workarounds:**
1. Supply external data files
2. Use defaults (e.g., SITEID = "001")
3. Derive from available data
4. Leave variables null with documentation

#### SDTM → OMOP Gaps

**Elements Lost in Conversion:**
- Adverse event severity grades (AESEV)
- Causality assessment (AEREL)
- Action taken (AEACN)
- Disposition reasons (DSDECOD specificity)
- Laboratory method details
- Sample collection time

**Workarounds:**
1. Store in OBSERVATION table
2. Create custom concepts
3. Use OMOP extensions
4. Document in metadata

---

### 4. Date and Time Granularity

#### Partial Dates

**SDTM:** Allows partial dates (YYYY, YYYY-MM, YYYY-MM-DD)
**OMOP:** Requires complete dates or NULL

**Conversion Strategy:**
- SDTM → OMOP: Impute missing components (typically 1st of month/year)
- OMOP → SDTM: Retain partial date information if available

#### Study Day Calculation

**SDTM Rules:**
- Day 1 = first day of reference period
- Days before reference are negative
- No Day 0

**OMOP:**
- No standard study day concept
- Can derive as needed

**Formula:**
```
IF event_date >= reference_date:
    study_day = (event_date - reference_date) + 1
ELSE:
    study_day = event_date - reference_date
```

---

### 5. Data Quality Issues

#### Completeness

**Requirements:**
- OMOP: More flexible with missing data
- SDTM: Stricter requirements for regulatory submission

**Common Issues:**
1. Missing specimen type for labs
2. Incomplete date information
3. Free-text instead of coded values
4. Missing units

#### Consistency

**Cross-Domain Dependencies:**
- USUBJID must match across all domains
- Date chronology must be logical
- Visit references must exist

**Validation Needed:**
1. USUBJID uniqueness in DM
2. All referenced visits exist in SV
3. Dates follow logical sequence
4. Required variables present

---

## Best Practices and Recommendations

### 1. Planning Phase

#### Requirements Gathering

**Key Questions:**
1. What is the intended use? (research, regulatory submission)
2. Which domains/tables are needed?
3. What is the source data quality?
4. Are external data sources available?
5. What are the validation requirements?

#### Gap Analysis

**Conduct thorough analysis of:**
- Available vs required data elements
- Vocabulary coverage
- Date completeness
- Visit structure alignment

**Document:**
- Assumptions made
- Data limitations
- Workarounds implemented
- External data needed

---

### 2. Mapping Phase

#### Vocabulary Mapping

**Approach:**
1. Use existing OHDSI mappings where available
2. Create custom concepts for unmapped codes
3. Document all mapping decisions
4. Version control mapping tables

**Tools:**
- Athena: OHDSI vocabulary browser
- Usagi: Automated concept mapping tool
- UMLS: Cross-reference vocabularies

#### Transformation Logic

**Document:**
- Source to target variable mapping
- Derivation logic for calculated fields
- Business rules applied
- Edge cases handling

**Example Documentation:**
```yaml
LBSTRESN:
  source: measurement.value_as_number
  transformation: direct_copy
  unit_conversion: 
    - mg/dL to mmol/L: multiply by 0.0555
  range_checks:
    - min: 0
    - max: 1000
  notes: Exclude measurements with operator concepts
```

---

### 3. Implementation Phase

#### Modular Design

**Benefits:**
- Easier testing
- Reusable components
- Maintainable code
- Parallel development

**Structure:**
```
ETL/
├── extractors/      # Domain-specific extractors
├── transformers/    # Transformation logic
├── loaders/         # Output generation
├── validators/      # Quality checks
└── config/         # Mappings and settings
```

#### Incremental Approach

**Process:**
1. Start with Demographics (foundation)
2. Add core domains (VS, LB)
3. Expand to other domains
4. Implement cross-domain validation

**Benefits:**
- Early feedback
- Risk mitigation
- Continuous improvement

---

### 4. Validation Phase

#### Multi-Level Validation

**Level 1: Technical Validation**
- Required variables present
- Data types correct
- Formats valid (dates, codes)
- Primary keys unique

**Level 2: Business Rules**
- Controlled terminology compliance
- Date logic (start ≤ end)
- Cross-domain consistency
- Value ranges reasonable

**Level 3: Clinical Review**
- Medical coding accuracy
- Clinical logic sound
- Edge cases handled appropriately
- Data loss acceptable

**Level 4: Regulatory (if applicable)**
- Pinnacle 21 validation
- CDISC conformance rules
- FDA/EMA requirements

---

### 5. Documentation Phase

#### Essential Documentation

**Technical Documentation:**
1. **ETL Specification**
   - Source to target mappings
   - Transformation logic
   - Business rules
   - Known limitations

2. **Data Dictionary**
   - Variable definitions
   - Controlled terminologies
   - Derivations
   - Examples

3. **Validation Report**
   - Tests performed
   - Results summary
   - Issues identified
   - Resolutions

**Regulatory Documentation (SDTM):**
1. **Define.xml**
   - Dataset metadata
   - Variable metadata
   - Controlled terminology
   - Analysis parameter values

2. **Reviewer's Guide**
   - Study overview
   - Dataset descriptions
   - Analysis conventions
   - Special considerations

---

## Tools and Software

### OHDSI Community Tools

#### 1. White Rabbit
**Purpose:** Source database exploration and profiling
**Features:**
- Scans source database structure
- Generates data profiles
- Identifies data types and distributions
- Creates scan report for mapping

**Use in Conversion:**
- Understand OMOP database content
- Identify available data elements
- Assess data quality

**URL:** https://github.com/OHDSI/WhiteRabbit

---

#### 2. Rabbit in a Hat
**Purpose:** Visual mapping documentation
**Features:**
- Graphical mapping interface
- Source to target linking
- Mapping documentation export
- ETL specification generation

**Limitations:**
Graphical approach becomes visually cumbersome when dealing with large number of tables and columns

**URL:** https://github.com/OHDSI/WhiteRabbit

---

#### 3. Usagi
**Purpose:** Automated source code to standard concept mapping
**Features:**
- Text similarity matching
- Concept search and selection
- Batch mapping capability
- Mapping export

**Use in Conversion:**
- Map OMOP concepts to CDISC terminology
- Find equivalent codes between vocabularies
- Generate mapping tables

**URL:** https://github.com/OHDSI/Usagi

---

#### 4. Athena
**Purpose:** OHDSI vocabulary browser and download
**Features:**
- Browse standardized vocabularies
- Search concepts
- View concept relationships
- Download vocabulary bundles

**Use in Conversion:**
- Explore available standard concepts
- Understand concept hierarchies
- Identify concept relationships
- Download vocabularies for ETL

**URL:** https://athena.ohdsi.org/

---

### ETL Development Tools

#### 5. OMOP-ETL Framework
**Authors:** Clinical AI group
**Features:**
- YAML-based mapping specifications
- Column-by-column transformation
- Web application interface
- SQL script generation

**Advantages:**
- Readable mapping logic
- Reusable across projects
- No direct data access needed
- Standardized approach

**URL:** 
- GitHub: https://github.com/clinical-ai/omop-etl
- Web App: https://www.omop.link

---

#### 6. Carrot
**Authors:** University of Nottingham
**Purpose:** Sensitive data conversion without direct access
**Features:**
- Rule-based mapping
- Federated approach
- Data quality checks
- Rule reuse

**Results:**
Used to create over 45,000 rules, and over 5 million patient records converted

**Advantages:**
- No data access required by mapping team
- Facilitates rule reuse
- Works alongside OHDSI tools

**URL:** Research paper in PMC (PMC12004012)

---

#### 7. IQVIA OMOP Converter
**Features:**
- End-to-end conversion workflow
- Interactive mapping interface
- Conversion monitoring
- Mapping reuse across versions

**Capabilities:**
- Data asset import
- Schema profiling
- Field mapping without SQL
- Real-time progress tracking

**Support:**
- OMOP CDM v5.2 and v5.3.1
- Future support for v6 and extensions
- On-premise or cloud deployment

**Citation:** OHDSI Symposium 2020 (Araujo)

---

### Commercial and Proprietary Tools

#### 8. Talend Open Studio
**Purpose:** General-purpose ETL tool
**Use Case:** Implement OMOP conversion workflows
**Features:**
- Visual workflow design
- Database connectivity
- Transformation components
- Job scheduling

---

#### 9. Informatica PowerCenter
**Purpose:** Enterprise ETL platform
**Use Case:** Large-scale OMOP/SDTM conversions
**Features:**
- High-volume data processing
- Complex transformation logic
- Parallel processing
- Monitoring and logging

---

### Validation Tools

#### 10. Pinnacle 21
**Purpose:** CDISC validation
**Features:**
- SDTM conformance rules
- ADaM validation
- Define.xml validation
- Regulatory compliance checks

**Use Case:** Validate OMOP→SDTM conversion output

---

#### 11. ACHILLES
**Purpose:** OMOP data quality assessment
**Features:**
- Data characterization
- Quality metrics
- Completeness analysis
- Visualization

**Use Case:** 
- Used along with OHDSI ICD-10 code standardized vocabularies for derivation logic generation

**URL:** https://github.com/OHDSI/Achilles

---

#### 12. Data Quality Dashboard
**Purpose:** OMOP CDM data quality visualization
**Features:**
- Interactive dashboards
- Quality metrics
- Trend analysis
- Drill-down capability

**URL:** https://github.com/OHDSI/DataQualityDashboard

---

## Future Directions

### 1. Standards Harmonization

#### Ongoing Efforts

**OHDSI Clinical Trials Working Group:**
- Developing clinical trial conventions for OMOP v6
- Proposing minimal changes to accommodate trial data
- Building consensus on best practices

**CDISC-OHDSI Collaboration:**
- Cross-organization working groups
- Shared vocabulary development
- Mapping reference implementations

**Goal:** Reduce conversion complexity through standards alignment

---

### 2. Automated Mapping Technologies

#### Machine Learning Applications

**Natural Language Processing:**
- Automated text-to-concept mapping
- Free-text medication extraction
- Adverse event narrative coding

**Examples:**
- Combining expert human review, medical thesaurus, and NLP of trial descriptions for optimal vocabulary mapping
- BERT sentence embedding for SDOH mapping
- Large Language Models for terminology harmonization

**Potential:**
- Reduce manual mapping effort
- Improve mapping consistency
- Handle edge cases better

---

#### Knowledge Graph Applications

**Approach:**
- Represent OMOP and SDTM as knowledge graphs
- Use graph algorithms for pathway finding
- Leverage semantic relationships

**Benefits:**
- Discover non-obvious mappings
- Identify data quality issues
- Generate mapping suggestions

---

### 3. Regulatory Evolution

#### FDA Perspectives

**Current State:**
- SDTM/ADaM required for submissions
- Increasing interest in RWD
- OMOP gaining recognition

**Potential Changes:**
- Use of OMOP CDM for submitting data to FDA would represent big change to current regulatory process
- Hybrid approach under consideration
- Pilot programs exploring alternatives

---

#### International Alignment

**Regional Considerations:**
- FDA (US): SDTM required
- EMA (Europe): SDTM accepted
- PMDA (Japan): SDTM required
- NMPA (China): SDTM preferred

**Trends:**
- Growing acceptance of RWD
- Recognition of OMOP value
- Need for efficient conversion

---

### 4. Tool Ecosystem Development

#### Needed Capabilities

**Enhanced Conversion Tools:**
1. Bidirectional conversion support
2. Semantic mapping suggestions
3. Quality assessment automation
4. Version control integration

**Validation Enhancements:**
1. Cross-standard validation
2. Real-time quality monitoring
3. Automated discrepancy resolution
4. Regulatory compliance checking

**Documentation Automation:**
1. Automated Define.xml generation
2. Mapping specification documentation
3. Traceability matrix creation
4. Reviewer's guide generation

---

### 5. Community Initiatives

#### OHDSI Network Expansion

**Goals:**
- Increase OMOP adoption globally
- Build shared mapping libraries
- Develop reference implementations
- Create training resources

**Projects:**
- COVID-19 studies (N3C, SCCM)
- Rare disease registries
- Multi-country collaborations
- Therapeutic area studies

---

#### Knowledge Sharing

**Resources Being Developed:**
1. **Mapping Libraries**
   - Shared mapping tables
   - Documented transformation logic
   - Quality metrics

2. **Best Practice Guides**
   - Domain-specific guidance
   - Case studies
   - Lessons learned

3. **Training Materials**
   - Online courses
   - Workshops
   - Certification programs

---

## Conclusions

### Key Takeaways

1. **Feasibility Demonstrated**
   - Multiple successful implementations
   - High conversion rates (>99% in some cases)
   - Both directions possible (OMOP↔SDTM)

2. **Challenges Are Addressable**
   - Vocabulary mapping solutions exist
   - Data quality issues can be managed
   - Tools continue to improve

3. **Value Proposition Clear**
   - Enables RWD for regulatory submissions
   - Facilitates multi-source research
   - Supports treatment development

4. **Community Support Strong**
   - Active OHDSI community
   - Growing industry adoption
   - Regulatory interest

### Recommendations

**For Organizations Starting Conversions:**
1. Begin with comprehensive gap analysis
2. Leverage existing OHDSI tools
3. Document all decisions thoroughly
4. Start small and iterate
5. Engage with OHDSI community

**For Tool Developers:**
1. Focus on automation where possible
2. Support bidirectional conversion
3. Build on existing OHDSI infrastructure
4. Provide clear documentation
5. Enable reuse and sharing

**For Regulators:**
1. Provide clear guidance on RWD use
2. Consider OMOP alongside SDTM
3. Support hybrid approaches
4. Engage with standards communities
5. Pilot innovative submissions

---

## References

### Primary Research Papers

1. Roddy W, et al. (2018). Converting clinical trial data between CDISC SDTM and OMOP CDM. ResearchGate. https://www.researchgate.net/publication/340416860

2. Anderson W, et al. (2023). From OMOP to CDISC SDTM: Successes, Challenges, and Future Opportunities. OHDSI Symposium. https://www.ohdsi.org/wp-content/uploads/2023/10/3-AndersonBriefreport-Wes-Anderson.pdf

3. Ransom J, et al. (2018). Leveraging the OMOP CDMv5 for CDISC SDTM RCT Data. OHDSI Poster. https://www.ohdsi.org/web/wiki/lib/exe/fetch.php?media=projects:workgroups:shyft-ohdsi-poster.pdf

4. Kallfelz M. (2020). Pathways for advanced transformation of CDISC SDTM data sets into OMOP CDM. OHDSI Symposium. https://www.ohdsi.org/wp-content/uploads/2020/10/Michael-Kallfelz-Kallfelz_Pathways_SDTM-OMOP_presentation.pdf

5. Multiple authors. (2022). Extract, transform, load framework for the conversion of health databases to OMOP CDM. PLOS One. DOI: 10.1371/journal.pone.0266911

6. Multiple authors. (2023). Conversion of CPRD AURUM data into the OMOP common data model. ScienceDirect. DOI: 10.1016/j.imu.2023.101346

7. Multiple authors. (2024). Harmonizing Norwegian registries onto OMOP common data model. International Journal of Medical Informatics. DOI: 10.1016/j.ijmedinf.2024.105653

8. Multiple authors. (2024). How to customize common data models for rare diseases: an OMOP-based implementation. Orphanet Journal of Rare Diseases. DOI: 10.1186/s13023-024-03312-9

### Technical Reports and Conference Presentations

9. Rutkowski MA, Shiralkar P. (2024). Usage of OMOP-CDM along with CDISC in Clinical Trials. PHUSE US Connect.

10. Multiple authors. (2024). Harmonization and Interoperability between OMOP CDM and CDISC-SDTM. PHUSE EU Connect.

11. Multiple authors. (2024). CDISC, FHIR, OMOP, or Hybrid Model. PHUSE US Connect 2024, Paper RE03.

12. Multiple authors. (2024). From Source to Submission: Getting the Best of Multiple Standards. PHUSE 2024, Paper DS04.

13. Multiple authors. (2022). RWD (OMOP) to SDTM (CDISC): A primer for your ETL journey. PharmaSUG 2022, Paper RW-160.

14. Araujo S. (2020). Automation of the OMOP conversion process using an end-to-end software tool. OHDSI Symposium.

### Community Resources

15. OHDSI Community. (2020-2022). Proposal: Clinical trial data conventions for OMOP CDM. GitHub Issue #358. https://github.com/OHDSI/CommonDataModel/issues/358

16. OHDSI. Standardized Data: The OMOP Common Data Model. https://www.ohdsi.org/data-standardization/

17. Pistoia Alliance. Common Data Models for clinical data. https://pistoiaalliance.atlassian.net/wiki/spaces/PUB/pages/3189735493/

18. OHDSI Forums. What is the difference between SDTM and OMOP CDM. https://forums.ohdsi.org/t/what-is-the-difference-between-sdtm-and-omop-cdm/2491

### Additional Resources

19. Multiple authors. (2023). Conversion of Sensitive Data to the OMOP CDM: Protocol for Development and Use of Carrot. PMC12004012.

20. Multiple authors. (2022). Mapping Emergency Medicine Data to the OMOP CDM. PMC11853007.

21. Multiple authors. (2024). Suitability of the OMOP CDM for Research Data. PubMed: 39575802.

---

## Appendix: Useful Links

### OHDSI Resources
- OHDSI Homepage: https://www.ohdsi.org/
- OMOP CDM Documentation: https://ohdsi.github.io/CommonDataModel/
- OHDSI Book: https://ohdsi.github.io/TheBookOfOhdsi/
- OHDSI Forums: https://forums.ohdsi.org/
- OHDSI GitHub: https://github.com/OHDSI/

### CDISC Resources
- CDISC Homepage: https://www.cdisc.org/
- SDTM Implementation Guide: https://www.cdisc.org/standards/foundational/sdtm
- ADaM Implementation Guide: https://www.cdisc.org/standards/foundational/adam
- CDISC Controlled Terminology: https://evs.nci.nih.gov/ftp1/CDISC/

### Tools
- Athena (Vocabularies): https://athena.ohdsi.org/
- White Rabbit & Rabbit in a Hat: https://github.com/OHDSI/WhiteRabbit
- Usagi: https://github.com/OHDSI/Usagi
- OMOP-ETL: https://www.omop.link
- ACHILLES: https://github.com/OHDSI/Achilles
- Data Quality Dashboard: https://github.com/OHDSI/DataQualityDashboard

### Regulatory
- FDA Data Standards: https://www.fda.gov/industry/fda-data-standards-advisory-board
- EMA Data Standards: https://www.ema.europa.eu/en/human-regulatory/research-development/data-medicines-iso-idmp-standards

---

## Document Information

**Version:** 1.0  
**Last Updated:** January 2026  
**Compiled by:** OMOP-CDISC ETL Project Team  
**Purpose:** Literature review to support ETL development

**Citation for this document:**
```
OMOP-CDISC ETL Project Team. (2026). Scientific Literature Review: 
OMOP-CDM to CDISC SDTM/ADaM Conversion. Version 1.0.
```
