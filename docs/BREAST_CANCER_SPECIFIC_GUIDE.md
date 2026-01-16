# Guía Específica: OMOP-CDM a CDISC para Cáncer de Mama

## Resumen Ejecutivo

Los datos de cáncer de mama requieren **extensiones oncológicas específicas** tanto en OMOP CDM como en CDISC SDTM. Esta guía detalla las modificaciones necesarias para el ETL cuando se trabaja con datos de pacientes con cáncer de mama.

---

## Tabla de Contenidos

1. [Extensión Oncológica OMOP](#extensión-oncológica-omop)
2. [Dominios SDTM Específicos para Oncología](#dominios-sdtm-específicos-para-oncología)
3. [Datos Clave en Cáncer de Mama](#datos-clave-en-cáncer-de-mama)
4. [Mapeos Específicos](#mapeos-específicos)
5. [Episodios de Enfermedad y Tratamiento](#episodios-de-enfermedad-y-tratamiento)
6. [Biomarcadores y Pruebas Genómicas](#biomarcadores-y-pruebas-genómicas)
7. [Regímenes de Quimioterapia](#regímenes-de-quimioterapia)
8. [Cambios al Código ETL](#cambios-al-código-etl)
9. [Ejemplos de Implementación](#ejemplos-de-implementación)

---

## Extensión Oncológica OMOP

### Tablas Adicionales Requeridas

La **Extensión Oncológica OMOP v5.4** añade tablas críticas para cáncer:

#### 1. EPISODE (Fundamental)
Tabla que agrega eventos clínicos de bajo nivel en abstracciones de alto nivel:

```sql
CREATE TABLE episode (
    episode_id INTEGER PRIMARY KEY,
    person_id INTEGER NOT NULL,
    episode_concept_id INTEGER NOT NULL,  -- Tipo de episodio
    episode_start_date DATE NOT NULL,
    episode_start_datetime TIMESTAMP,
    episode_end_date DATE,
    episode_end_datetime TIMESTAMP,
    episode_parent_id INTEGER,  -- Para episodios anidados
    episode_number INTEGER,  -- Número de línea de tratamiento
    episode_object_concept_id INTEGER,  -- Diagnóstico o tratamiento
    episode_type_concept_id INTEGER NOT NULL,
    episode_source_value VARCHAR(50),
    episode_source_concept_id INTEGER
);
```

**Conceptos clave para cáncer de mama:**
- `32531` - Disease Episode
- `32532` - Treatment Regimen
- `32533` - Treatment Cycle

#### 2. EPISODE_EVENT
Conecta eventos clínicos a episodios:

```sql
CREATE TABLE episode_event (
    episode_id INTEGER NOT NULL,
    event_id INTEGER NOT NULL,
    episode_event_field_concept_id INTEGER NOT NULL,  -- Tabla del evento
    PRIMARY KEY (episode_id, event_id, episode_event_field_concept_id)
);
```

#### 3. MEASUREMENT (Extensiones)
Campos adicionales para oncología:

```sql
ALTER TABLE measurement ADD COLUMN
    modifier_concept_id INTEGER;  -- Modificadores diagnósticos

ALTER TABLE measurement ADD COLUMN
    modifier_source_value VARCHAR(50);
```

---

### Vocabularios Oncológicos

#### ICD-O-3 (International Classification of Diseases for Oncology)
- Topografía: Ubicación del tumor (C50.x para mama)
- Morfología: Tipo histológico (8500/3 = Carcinoma ductal infiltrante)

**Ejemplo para cáncer de mama:**
```
ICD-O-3: 8500/3-C50.9
- 8500/3: Carcinoma ductal infiltrante
- C50.9: Mama, sin especificación adicional
```

#### HemOnc
Vocabulario específico para:
- Regímenes de quimioterapia
- Componentes de regímenes
- Horarios y dosis

**Ejemplo regímenes para cáncer de mama:**
- AC (Doxorubicin + Cyclophosphamide)
- TCH (Docetaxel + Carboplatin + Trastuzumab)
- Paclitaxel + Trastuzumab + Pertuzumab

#### NAACCR (North American Association of Central Cancer Registries)
- Variables estándar de registros de cáncer
- Estadificación TNM
- Biomarcadores

---

## Dominios SDTM Específicos para Oncología

### Dominios Estándar Utilizados

| Dominio | Descripción | Uso en Cáncer de Mama |
|---------|-------------|----------------------|
| **TU** | Tumor Identification | Características del tumor primario |
| **TR** | Tumor Results | Tamaño, grado, invasión |
| **RS** | Disease Response | Respuesta al tratamiento (RECIST) |
| **DD** | Death Details | Detalles de fallecimiento |
| **MI** | Microscopic Findings | Histopatología, IHQ |

### Dominios Complementarios

| Dominio | Datos Específicos para Mama |
|---------|---------------------------|
| **DM** | Edad al diagnóstico, menopausia |
| **MH** | Historia familiar de cáncer |
| **PR** | Cirugías (mastectomía, lumpectomía) |
| **CM** | Terapia hormonal, inmunoterapia |
| **LB** | CA 15-3, CEA |
| **GF** | Mutaciones BRCA1/BRCA2, PIK3CA |

---

## Datos Clave en Cáncer de Mama

### 1. Características del Tumor

#### Estadificación TNM
**OMOP:** MEASUREMENT table con modifier
**SDTM:** TU domain

```yaml
TNM_Components:
  T_stage:
    omop_concept: 36769243  # Primary tumor (T)
    sdtm_variable: TUTESTCD = "TSTAGE"
    values: T0, T1, T1a, T1b, T1c, T2, T3, T4
    
  N_stage:
    omop_concept: 36768594  # Regional lymph nodes (N)
    sdtm_variable: TUTESTCD = "NSTAGE"
    values: N0, N1, N1a, N1b, N2, N3
    
  M_stage:
    omop_concept: 36769301  # Distant metastasis (M)
    sdtm_variable: TUTESTCD = "MSTAGE"
    values: M0, M1
    
  Overall_stage:
    omop_concept: 1635601  # Cancer stage
    sdtm_variable: TUTESTCD = "STAGE"
    values: Stage 0, I, IIA, IIB, IIIA, IIIB, IIIC, IV
```

#### Tipo Histológico
```yaml
Histology:
  Ductal_Carcinoma:
    icd_o3: 8500/3
    omop_concept: 4112853
    sdtm_variable: TUMORPHOL = "DUCTAL CARCINOMA"
    
  Lobular_Carcinoma:
    icd_o3: 8520/3
    omop_concept: 4103357
    sdtm_variable: TUMORPHOL = "LOBULAR CARCINOMA"
    
  Mixed:
    icd_o3: 8522/3
    omop_concept: 4290270
    sdtm_variable: TUMORPHOL = "MIXED DUCTAL AND LOBULAR"
```

#### Grado Histológico
```yaml
Grade:
  omop_table: MEASUREMENT
  omop_concept: 35918322  # Histologic grade
  sdtm_domain: MI
  sdtm_variable: MITEST = "GRADE"
  values:
    - Grade 1 (Well differentiated)
    - Grade 2 (Moderately differentiated)
    - Grade 3 (Poorly differentiated)
```

---

### 2. Biomarcadores (CRÍTICO para Cáncer de Mama)

#### Receptores Hormonales

**Receptor de Estrógeno (ER):**
```yaml
ER_Status:
  omop_concept: 40758570  # Estrogen receptor assay
  omop_table: MEASUREMENT
  sdtm_domain: MI
  sdtm_testcd: ERSTAT
  sdtm_test: "Estrogen Receptor Status"
  values:
    positive: ER+, Positive, >1%
    negative: ER-, Negative, 0%
  measurement_unit: "%"
  clinical_cutoff: "≥1% positive cells"
```

**Receptor de Progesterona (PR):**
```yaml
PR_Status:
  omop_concept: 40758571  # Progesterone receptor assay
  omop_table: MEASUREMENT
  sdtm_domain: MI
  sdtm_testcd: PRSTAT
  sdtm_test: "Progesterone Receptor Status"
  values:
    positive: PR+, Positive, >1%
    negative: PR-, Negative, 0%
  measurement_unit: "%"
  clinical_cutoff: "≥1% positive cells"
```

#### HER2 (Receptor 2 del Factor de Crecimiento Epidérmico Humano)

```yaml
HER2_Status:
  # Prueba IHQ (Inmunohistoquímica)
  IHQ:
    omop_concept: 36304419  # HER2 IHC
    sdtm_testcd: HER2IHC
    sdtm_test: "HER2 IHC Status"
    values:
      - "0" (Negative)
      - "1+" (Negative)
      - "2+" (Equivocal, requires FISH)
      - "3+" (Positive)
  
  # Prueba FISH (Fluorescence In Situ Hybridization)
  FISH:
    omop_concept: 36304420  # HER2 FISH
    sdtm_testcd: HER2FISH
    sdtm_test: "HER2 FISH Status"
    result_type: ratio
    cutoff: "≥2.0 = Amplified"
  
  # Resultado Final
  Overall_Status:
    sdtm_testcd: HER2STAT
    values: [Positive, Negative, Equivocal]
```

#### Ki-67 (Índice de Proliferación)
```yaml
Ki67:
  omop_concept: 36305249
  sdtm_testcd: KI67
  sdtm_test: "Ki-67 Proliferation Index"
  measurement_unit: "%"
  interpretation:
    low: <14%
    intermediate: 14-20%
    high: >20%
```

---

### 3. Subtipos Moleculares

**Clasificación basada en biomarcadores:**

```yaml
Molecular_Subtypes:
  Luminal_A:
    criteria:
      - ER positive
      - HER2 negative
      - Ki-67 low (<14%)
      - PR ≥20%
    omop_concept: Custom concept needed
    sdtm_domain: SUPPTU
    sdtm_qnam: MOLSUBTYP
    
  Luminal_B_HER2_negative:
    criteria:
      - ER positive
      - HER2 negative
      - Ki-67 high (≥14%) OR PR <20%
    
  Luminal_B_HER2_positive:
    criteria:
      - ER positive
      - HER2 positive
      - Any Ki-67
      - Any PR
    
  HER2_enriched:
    criteria:
      - ER negative
      - PR negative
      - HER2 positive
    
  Triple_negative:
    criteria:
      - ER negative
      - PR negative
      - HER2 negative
    prognosis: Generally worse
    treatment: Chemotherapy (no hormonal/anti-HER2)
```

---

### 4. Mutaciones Genéticas

#### BRCA1/BRCA2
```yaml
BRCA_Testing:
  omop_table: MEASUREMENT or OBSERVATION
  omop_vocab: LOINC, NCIt
  
  BRCA1:
    omop_concept: 36031453
    sdtm_domain: GF (Genetic Findings)
    sdtm_testcd: BRCA1
    sdtm_test: "BRCA1 Gene Mutation Status"
    values:
      - Pathogenic mutation detected
      - Variant of uncertain significance
      - No mutation detected
    
  BRCA2:
    omop_concept: 36031454
    sdtm_domain: GF
    sdtm_testcd: BRCA2
    values: [Same as BRCA1]
```

#### Otras Mutaciones Relevantes
```yaml
Other_Mutations:
  PIK3CA:
    omop_concept: 36305647
    sdtm_testcd: PIK3CA
    clinical_significance: Target for alpelisib
    
  TP53:
    omop_concept: 36305648
    sdtm_testcd: TP53
    clinical_significance: Prognostic marker
    
  ESR1:
    omop_concept: 36305649
    sdtm_testcd: ESR1
    clinical_significance: Endocrine resistance
```

---

## Mapeos Específicos

### Mapping Table: OMOP → SDTM TU Domain

```yaml
tumor_identification:
  domain: TU
  omop_sources:
    - CONDITION_OCCURRENCE (primary diagnosis)
    - MEASUREMENT (tumor characteristics)
    - OBSERVATION (clinical notes)
  
  variables:
    TUTESTCD:
      - TUMIDENT: Tumor identification
      - TUMSIDE: Tumor laterality (left/right breast)
      - TUMLOC: Tumor location (quadrant)
      - TUMSIZE: Tumor size
      - HISTOTYP: Histological type
      - TSTAGE: T stage
      - NSTAGE: N stage
      - MSTAGE: M stage
      - STAGE: Overall stage
```

### Mapping Table: OMOP EPISODE → SDTM TR Domain

```yaml
tumor_results:
  domain: TR
  omop_source: EPISODE + linked MEASUREMENT
  
  variables:
    TRTESTCD:
      - TUMRESP: Tumor response (RECIST criteria)
      - DIAMETER: Target lesion diameter
      - NEWLES: New lesions
      - PDIND: Progressive disease indicator
      
  recist_criteria:
    Complete_Response:
      code: CR
      definition: Disappearance of all target lesions
      
    Partial_Response:
      code: PR
      definition: ≥30% decrease in sum of diameters
      
    Progressive_Disease:
      code: PD
      definition: ≥20% increase in sum of diameters
      
    Stable_Disease:
      code: SD
      definition: Neither PR nor PD
```

---

## Episodios de Enfermedad y Tratamiento

### Estructura de Episodios para Cáncer de Mama

```
BREAST CANCER DISEASE EPISODE
├── Initial Diagnosis Episode
│   ├── Screening Detection
│   ├── Diagnostic Workup
│   └── Staging
│
├── Treatment Episode 1 (Neoadjuvant)
│   ├── Treatment Regimen: AC
│   │   ├── Cycle 1
│   │   ├── Cycle 2
│   │   ├── Cycle 3
│   │   └── Cycle 4
│   └── Treatment Regimen: Paclitaxel
│       ├── Cycle 1-12
│       └── Response Assessment
│
├── Surgery Episode
│   └── Mastectomy + Sentinel Node Biopsy
│
├── Treatment Episode 2 (Adjuvant)
│   ├── Radiation Therapy
│   └── Hormone Therapy (Tamoxifen)
│
├── Surveillance Episode
│   ├── Regular follow-ups
│   ├── Imaging
│   └── Tumor markers
│
└── Recurrence Episode (if applicable)
    ├── Local recurrence
    └── Metastatic disease
```

### Código de Ejemplo: Crear Episodios

```python
def create_breast_cancer_episodes(omop_data):
    """
    Crea episodios de enfermedad y tratamiento para cáncer de mama
    """
    episodes = []
    
    # 1. Episodio de Diagnóstico Inicial
    diagnosis_conditions = omop_data['condition_occurrence'][
        omop_data['condition_occurrence']['condition_concept_id'].isin([
            4112853,  # Ductal carcinoma
            4103357,  # Lobular carcinoma
            # ... otros códigos de cáncer de mama
        ])
    ]
    
    for person_id in diagnosis_conditions['person_id'].unique():
        person_dx = diagnosis_conditions[
            diagnosis_conditions['person_id'] == person_id
        ].sort_values('condition_start_date')
        
        first_diagnosis = person_dx.iloc[0]
        
        episodes.append({
            'episode_id': generate_episode_id(),
            'person_id': person_id,
            'episode_concept_id': 32531,  # Disease Episode
            'episode_start_date': first_diagnosis['condition_start_date'],
            'episode_object_concept_id': first_diagnosis['condition_concept_id'],
            'episode_type_concept_id': 32545,  # Breast Cancer Episode
            'episode_source_value': 'BREAST_CANCER_DIAGNOSIS'
        })
    
    # 2. Episodios de Tratamiento
    treatment_regimens = identify_breast_cancer_regimens(omop_data)
    
    for regimen in treatment_regimens:
        episodes.append({
            'episode_id': generate_episode_id(),
            'person_id': regimen['person_id'],
            'episode_concept_id': 32532,  # Treatment Regimen
            'episode_start_date': regimen['start_date'],
            'episode_end_date': regimen['end_date'],
            'episode_parent_id': get_parent_disease_episode(person_id),
            'episode_number': regimen['line_of_therapy'],
            'episode_object_concept_id': regimen['regimen_concept_id'],
            'episode_source_value': regimen['regimen_name']
        })
        
        # 3. Ciclos de Tratamiento (nested episodes)
        for cycle_num, cycle in enumerate(regimen['cycles'], 1):
            episodes.append({
                'episode_id': generate_episode_id(),
                'person_id': regimen['person_id'],
                'episode_concept_id': 32533,  # Treatment Cycle
                'episode_start_date': cycle['start_date'],
                'episode_end_date': cycle['end_date'],
                'episode_parent_id': regimen['episode_id'],
                'episode_number': cycle_num,
                'episode_source_value': f"{regimen['regimen_name']}_CYCLE_{cycle_num}"
            })
    
    return pd.DataFrame(episodes)


def identify_breast_cancer_regimens(omop_data):
    """
    Identifica regímenes de quimioterapia para cáncer de mama
    usando patrones de HemOnc
    """
    drug_exposures = omop_data['drug_exposure']
    
    # Definir patrones de regímenes comunes
    regimens = {
        'AC': {
            'drugs': [1703653, 1728416],  # Doxorubicin, Cyclophosphamide
            'window_days': 21,
            'expected_cycles': 4
        },
        'TCH': {
            'drugs': [1714277, 1713332, 1728416],  # Docetaxel, Carboplatin, Trastuzumab
            'window_days': 21,
            'expected_cycles': 6
        },
        'FEC': {
            'drugs': [1727544, 1703653, 1728416],  # 5-FU, Epirubicin, Cyclophosphamide
            'window_days': 21,
            'expected_cycles': 6
        }
    }
    
    identified_regimens = []
    
    # Algoritmo de identificación de patrones
    # ... (lógica detallada de matching)
    
    return identified_regimens
```

---

## Biomarcadores y Pruebas Genómicas

### Mapping Detallado

#### Inmunohistoquímica (IHC)

```python
ihc_mapping = {
    'ER': {
        'omop_concept_id': 40758570,
        'omop_table': 'MEASUREMENT',
        'value_as_concept_id': {
            'positive': 45884084,
            'negative': 45878583
        },
        'value_as_number': '% positive cells',
        'unit_concept_id': 8554,  # percent
        'sdtm_domain': 'MI',
        'sdtm_testcd': 'ERSTAT',
        'sdtm_test': 'Estrogen Receptor Status',
        'sdtm_result_mapping': {
            'positive': 'POSITIVE',
            'negative': 'NEGATIVE'
        }
    },
    
    'PR': {
        'omop_concept_id': 40758571,
        'omop_table': 'MEASUREMENT',
        'sdtm_domain': 'MI',
        'sdtm_testcd': 'PRSTAT',
        # Similar structure...
    },
    
    'HER2': {
        'omop_concept_id': 36304419,
        'omop_table': 'MEASUREMENT',
        'sdtm_domain': 'MI',
        'sdtm_testcd': 'HER2STAT',
        'possible_values': ['0', '1+', '2+', '3+'],
        'interpretation': {
            '0': 'NEGATIVE',
            '1+': 'NEGATIVE',
            '2+': 'EQUIVOCAL',
            '3+': 'POSITIVE'
        }
    }
}
```

#### Pruebas Genéticas

```python
genetic_testing_mapping = {
    'BRCA1': {
        'omop_concept_id': 36031453,
        'omop_table': 'MEASUREMENT',
        'sdtm_domain': 'GF',
        'sdtm_testcd': 'BRCA1',
        'sdtm_test': 'BRCA1 Gene Mutation Analysis',
        'result_types': [
            'Pathogenic',
            'Likely Pathogenic',
            'Variant of Uncertain Significance',
            'Likely Benign',
            'Benign',
            'No Mutation Detected'
        ]
    },
    
    'OncotypeDX': {
        'omop_concept_id': 36305250,  # Custom concept
        'omop_table': 'MEASUREMENT',
        'value_as_number': 'Recurrence Score (0-100)',
        'sdtm_domain': 'GF',
        'sdtm_testcd': 'ONCOTYPE',
        'sdtm_test': 'Oncotype DX Recurrence Score',
        'interpretation': {
            'low_risk': '<18',
            'intermediate_risk': '18-30',
            'high_risk': '>30'
        }
    },
    
    'MammaPrint': {
        'omop_concept_id': 36305251,  # Custom concept
        'sdtm_domain': 'GF',
        'sdtm_testcd': 'MAMMAPRINT',
        'result_types': ['Low Risk', 'High Risk']
    }
}
```

---

## Regímenes de Quimioterapia

### Regímenes Comunes en Cáncer de Mama

```yaml
neoadjuvant_adjuvant_regimens:
  AC:
    name: "Doxorubicin + Cyclophosphamide"
    hemonc_concept: 35803392
    components:
      - drug: Doxorubicin
        dose: 60 mg/m²
        route: IV
        day: 1
      - drug: Cyclophosphamide
        dose: 600 mg/m²
        route: IV
        day: 1
    cycle_length: 21 days
    typical_cycles: 4
    
  TCH:
    name: "Docetaxel + Carboplatin + Trastuzumab"
    hemonc_concept: 35803393
    indication: HER2-positive
    components:
      - drug: Docetaxel
        dose: 75 mg/m²
        day: 1
      - drug: Carboplatin
        dose: AUC 6
        day: 1
      - drug: Trastuzumab
        loading_dose: 8 mg/kg
        maintenance_dose: 6 mg/kg
        day: 1
    cycle_length: 21 days
    typical_cycles: 6
    
  dose_dense_AC_Paclitaxel:
    name: "ddAC-T"
    phases:
      - phase: "AC"
        cycles: 4
        cycle_length: 14 days
      - phase: "Paclitaxel"
        cycles: 4
        cycle_length: 14 days

metastatic_regimens:
  capecitabine_plus_trastuzumab:
    name: "Capecitabine + Trastuzumab + Pertuzumab"
    hemonc_concept: 35803394
    indication: HER2-positive metastatic
    line_of_therapy: First-line or beyond
    
  eribulin:
    name: "Eribulin"
    hemonc_concept: 35803395
    indication: Metastatic after anthracycline + taxane
    line_of_therapy: Second-line or beyond

hormonal_therapy:
  tamoxifen:
    name: "Tamoxifen"
    indication: ER-positive, premenopausal
    typical_duration: 5-10 years
    
  aromatase_inhibitors:
    drugs: [Letrozole, Anastrozole, Exemestane]
    indication: ER-positive, postmenopausal
    typical_duration: 5-10 years
    
  CDK4_6_inhibitors:
    drugs: [Palbociclib, Ribociclib, Abemaciclib]
    combination_with: Aromatase inhibitor or Fulvestrant
    indication: HR-positive, HER2-negative metastatic
```

### Código: Identificar Regímenes

```python
class BreastCancerRegimenIdentifier:
    """
    Identifica regímenes de quimioterapia específicos de cáncer de mama
    """
    
    def __init__(self, omop_data, hemonc_vocabulary):
        self.drug_exposures = omop_data['drug_exposure']
        self.hemonc = hemonc_vocabulary
        
    def identify_AC_regimen(self, person_id):
        """
        Identifica ciclos de régimen AC (Doxorubicin + Cyclophosphamide)
        """
        person_drugs = self.drug_exposures[
            self.drug_exposures['person_id'] == person_id
        ].sort_values('drug_exposure_start_date')
        
        # Buscar doxorubicin
        doxorubicin = person_drugs[
            person_drugs['drug_concept_id'] == 1703653
        ]
        
        # Buscar cyclophosphamide
        cyclophosphamide = person_drugs[
            person_drugs['drug_concept_id'] == 1728416
        ]
        
        cycles = []
        for _, dox_exposure in doxorubicin.iterrows():
            dox_date = dox_exposure['drug_exposure_start_date']
            
            # Buscar cyclophosphamide en ventana de +/- 3 días
            cyclo_same_cycle = cyclophosphamide[
                (cyclophosphamide['drug_exposure_start_date'] >= dox_date - pd.Timedelta(days=3)) &
                (cyclophosphamide['drug_exposure_start_date'] <= dox_date + pd.Timedelta(days=3))
            ]
            
            if not cyclo_same_cycle.empty:
                cycles.append({
                    'cycle_start_date': dox_date,
                    'regimen': 'AC',
                    'components': [
                        {
                            'drug': 'Doxorubicin',
                            'exposure_id': dox_exposure['drug_exposure_id'],
                            'dose': dox_exposure['quantity'],
                            'unit': dox_exposure['dose_unit_concept_id']
                        },
                        {
                            'drug': 'Cyclophosphamide',
                            'exposure_id': cyclo_same_cycle.iloc[0]['drug_exposure_id'],
                            'dose': cyclo_same_cycle.iloc[0]['quantity'],
                            'unit': cyclo_same_cycle.iloc[0]['dose_unit_concept_id']
                        }
                    ]
                })
        
        return self._group_into_regimen_episode(cycles)
    
    def identify_hormonal_therapy(self, person_id):
        """
        Identifica terapia hormonal para cáncer de mama
        """
        person_drugs = self.drug_exposures[
            self.drug_exposures['person_id'] == person_id
        ]
        
        hormonal_agents = {
            'Tamoxifen': 1703653,
            'Letrozole': 1713332,
            'Anastrozole': 1728416,
            'Exemestane': 1714277,
            'Fulvestrant': 1727544
        }
        
        hormonal_exposures = []
        for agent_name, concept_id in hormonal_agents.items():
            agent_exposure = person_drugs[
                person_drugs['drug_concept_id'] == concept_id
            ]
            
            if not agent_exposure.empty:
                hormonal_exposures.append({
                    'agent': agent_name,
                    'start_date': agent_exposure['drug_exposure_start_date'].min(),
                    'end_date': agent_exposure['drug_exposure_end_date'].max(),
                    'duration_days': (
                        agent_exposure['drug_exposure_end_date'].max() - 
                        agent_exposure['drug_exposure_start_date'].min()
                    ).days
                })
        
        return hormonal_exposures
```

---

## Cambios al Código ETL

### 1. Actualizar Extractor OMOP

```python
# src/extractors/omop_extractor_oncology.py

class OMOPOncologyExtractor(OMOPExtractor):
    """
    Extractor especializado para datos oncológicos
    Extiende OMOPExtractor básico
    """
    
    # Tablas adicionales de extensión oncológica
    ONCOLOGY_TABLES = [
        'episode',
        'episode_event'
    ]
    
    def extract_breast_cancer_cohort(self, include_biomarkers=True):
        """
        Extrae cohorte completa de cáncer de mama
        """
        # 1. Identificar pacientes con cáncer de mama
        breast_cancer_concepts = [
            4112853,  # Ductal carcinoma of breast
            4103357,  # Lobular carcinoma of breast
            4290270,  # Mixed ductal and lobular carcinoma
            # ... más conceptos
        ]
        
        query = f"""
        SELECT DISTINCT person_id
        FROM {self.schema}.condition_occurrence
        WHERE condition_concept_id IN ({','.join(map(str, breast_cancer_concepts))})
        """
        
        person_ids = pd.read_sql(query, self.engine)['person_id'].tolist()
        
        # 2. Extraer datos core
        omop_data = self.extract_all(person_ids)
        
        # 3. Extraer tablas de extensión oncológica
        omop_data['episode'] = self.extract_table('episode', person_ids)
        omop_data['episode_event'] = self.extract_table('episode_event')
        
        # 4. Extraer biomarcadores si se solicita
        if include_biomarkers:
            omop_data['biomarkers'] = self.extract_breast_cancer_biomarkers(person_ids)
        
        return omop_data
    
    def extract_breast_cancer_biomarkers(self, person_ids):
        """
        Extrae biomarcadores específicos de cáncer de mama
        """
        biomarker_concepts = {
            'ER': 40758570,
            'PR': 40758571,
            'HER2_IHC': 36304419,
            'HER2_FISH': 36304420,
            'Ki67': 36305249,
            'BRCA1': 36031453,
            'BRCA2': 36031454
        }
        
        query = f"""
        SELECT 
            m.person_id,
            m.measurement_id,
            m.measurement_concept_id,
            c.concept_name as biomarker_name,
            m.measurement_date,
            m.value_as_number,
            m.value_as_concept_id,
            vc.concept_name as value_name,
            m.unit_concept_id,
            u.concept_name as unit_name,
            m.modifier_concept_id,
            mc.concept_name as modifier_name
        FROM {self.schema}.measurement m
        JOIN {self.schema}.concept c ON m.measurement_concept_id = c.concept_id
        LEFT JOIN {self.schema}.concept vc ON m.value_as_concept_id = vc.concept_id
        LEFT JOIN {self.schema}.concept u ON m.unit_concept_id = u.concept_id
        LEFT JOIN {self.schema}.concept mc ON m.modifier_concept_id = mc.concept_id
        WHERE m.person_id IN ({','.join(map(str, person_ids))})
        AND m.measurement_concept_id IN ({','.join(map(str, biomarker_concepts.values()))})
        ORDER BY m.person_id, m.measurement_date
        """
        
        return pd.read_sql(query, self.engine)
```

### 2. Crear Transformers Oncológicos

```python
# src/transformers/tu_transformer.py

class TUTransformer:
    """
    Transformer para dominio TU (Tumor Identification)
    """
    
    def transform(self, omop_data):
        """
        Transforma datos OMOP a dominio SDTM TU
        """
        conditions = omop_data['condition_occurrence']
        measurements = omop_data['measurement']
        episodes = omop_data.get('episode', pd.DataFrame())
        
        tu = pd.DataFrame()
        
        # Identificadores
        tu['STUDYID'] = self.study_id
        tu['DOMAIN'] = 'TU'
        tu['USUBJID'] = self._create_usubjid(conditions)
        tu['TUSEQ'] = self._create_sequence(conditions)
        
        # Identificación del tumor
        tu['TUTESTCD'] = self._map_test_code(conditions, measurements)
        tu['TUTEST'] = self._map_test_name(conditions, measurements)
        
        # Resultados
        tu['TUORRES'] = self._get_original_result(conditions, measurements)
        tu['TUSTRESC'] = self._get_standard_result(conditions, measurements)
        
        # Lateralidad (izquierda/derecha)
        tu['TULAT'] = self._determine_laterality(conditions)
        
        # Localización
        tu['TULOC'] = self._determine_location(conditions)
        
        # Método de evaluación
        tu['TUMETHOD'] = self._determine_method(measurements)
        
        # Fechas
        tu['TUDTC'] = self._format_datetime(conditions)
        
        # Link a episodio si existe
        if not episodes.empty:
            tu['TUEPID'] = self._link_to_episode(conditions, episodes)
        
        return tu
    
    def _determine_laterality(self, conditions):
        """
        Determina lateralidad del tumor de mama
        """
        laterality_map = {
            'left': 'LEFT',
            'right': 'RIGHT',
            'bilateral': 'BILATERAL'
        }
        
        # Buscar en source_value o modifier
        # Implementar lógica específica
        pass
    
    def _determine_location(self, conditions):
        """
        Determina ubicación del tumor (cuadrante de mama)
        """
        location_map = {
            'upper outer': 'UPPER OUTER QUADRANT',
            'upper inner': 'UPPER INNER QUADRANT',
            'lower outer': 'LOWER OUTER QUADRANT',
            'lower inner': 'LOWER INNER QUADRANT',
            'central': 'CENTRAL PORTION'
        }
        
        # Implementar lógica de mapeo
        pass
```

```python
# src/transformers/mi_transformer.py

class MITransformer:
    """
    Transformer para dominio MI (Microscopic Findings)
    Incluye IHQ y otros hallazgos patológicos
    """
    
    def transform(self, omop_data):
        """
        Transforma biomarcadores OMOP a dominio SDTM MI
        """
        biomarkers = omop_data.get('biomarkers', pd.DataFrame())
        
        if biomarkers.empty:
            return pd.DataFrame()
        
        mi = pd.DataFrame()
        
        # Identificadores
        mi['STUDYID'] = self.study_id
        mi['DOMAIN'] = 'MI'
        mi['USUBJID'] = self._create_usubjid(biomarkers)
        mi['MISEQ'] = self._create_sequence(biomarkers)
        
        # Test information
        mi['MITESTCD'] = self._map_biomarker_code(biomarkers)
        mi['MITEST'] = biomarkers['biomarker_name']
        
        # Resultados
        mi['MIORRES'] = self._get_original_result(biomarkers)
        mi['MIORRESU'] = biomarkers['unit_name']
        mi['MISTRESC'] = self._get_standard_result(biomarkers)
        mi['MISTRESN'] = biomarkers['value_as_number']
        mi['MISTRESU'] = self._get_standard_unit(biomarkers)
        
        # Método
        mi['MIMETHOD'] = self._determine_method(biomarkers)
        
        # Specimen
        mi['MISPEC'] = 'TUMOR TISSUE'
        
        # Fechas
        mi['MIDTC'] = self._format_datetime(biomarkers)
        
        return mi
    
    def _map_biomarker_code(self, biomarkers):
        """
        Mapea códigos de biomarcadores a códigos SDTM
        """
        code_map = {
            40758570: 'ERSTAT',    # ER
            40758571: 'PRSTAT',    # PR
            36304419: 'HER2IHC',   # HER2 IHC
            36304420: 'HER2FISH',  # HER2 FISH
            36305249: 'KI67',      # Ki-67
        }
        
        return biomarkers['measurement_concept_id'].map(code_map)
```

### 3. Actualizar Configuración

```yaml
# config/breast_cancer_config.yaml

study_info:
  study_id: "BC001"
  study_name: "Breast Cancer Observational Study"
  indication: "Breast Cancer"
  cancer_type: "Breast"
  
  # Breast cancer specific
  molecular_subtypes_required: true
  biomarkers_required: true
  staging_required: true

omop_database:
  use_oncology_extension: true
  oncology_tables:
    - episode
    - episode_event

sdtm:
  # Dominios oncológicos adicionales
  oncology_domains:
    - TU  # Tumor Identification
    - TR  # Tumor Results
    - RS  # Disease Response
    - MI  # Microscopic Findings
    - GF  # Genetic Findings
    - DD  # Death Details

# Mapeos específicos de cáncer de mama
breast_cancer_mappings:
  molecular_subtypes:
    luminal_a:
      criteria:
        ER: positive
        HER2: negative
        Ki67: "<14%"
        PR: "≥20%"
    
    triple_negative:
      criteria:
        ER: negative
        PR: negative
        HER2: negative
  
  staging_system: "AJCC 8th Edition"
  
  key_biomarkers:
    - ER
    - PR
    - HER2
    - Ki67
    - BRCA1
    - BRCA2
```

---

## Ejemplos de Implementación

### Ejemplo Completo: Paciente con Cáncer de Mama

```python
# Ejemplo de uso del ETL para cáncer de mama

from src.extractors.omop_extractor_oncology import OMOPOncologyExtractor
from src.transformers.tu_transformer import TUTransformer
from src.transformers.mi_transformer import MITransformer
from src.transformers.tr_transformer import TRTransformer

# 1. Inicializar extractor oncológico
config = load_config('config/breast_cancer_config.yaml')
extractor = OMOPOncologyExtractor(config['omop_database'])

# 2. Extraer cohorte de cáncer de mama
print("Extracting breast cancer cohort...")
omop_data = extractor.extract_breast_cancer_cohort(include_biomarkers=True)

print(f"Extracted {len(omop_data['person'].person_id.unique())} patients")
print(f"Biomarkers: {len(omop_data['biomarkers'])} measurements")
print(f"Episodes: {len(omop_data['episode'])} episodes")

# 3. Transformar a dominios SDTM
print("\nTransforming to SDTM domains...")

# Demographics (estándar)
dm_transformer = DMTransformer(config['study_info'])
dm = dm_transformer.transform(omop_data)

# Tumor Identification
tu_transformer = TUTransformer(config['study_info'])
tu = tu_transformer.transform(omop_data)

# Microscopic Findings (biomarcadores)
mi_transformer = MITransformer(config['study_info'])
mi = mi_transformer.transform(omop_data)

# Tumor Results (respuesta)
tr_transformer = TRTransformer(config['study_info'])
tr = tr_transformer.transform(omop_data)

# 4. Validar
print("\nValidating SDTM domains...")
validation_results = validate_oncology_domains({
    'DM': dm,
    'TU': tu,
    'MI': mi,
    'TR': tr
})

# 5. Generar reportes
print("\nGenerating reports...")
generate_breast_cancer_summary(omop_data, {
    'DM': dm,
    'TU': tu,
    'MI': mi,
    'TR': tr
})
```

### Reporte de Ejemplo

```python
def generate_breast_cancer_summary(omop_data, sdtm_data):
    """
    Genera reporte resumido de cohorte de cáncer de mama
    """
    dm = sdtm_data['DM']
    mi = sdtm_data['MI']
    
    print("\n" + "="*60)
    print("BREAST CANCER COHORT SUMMARY")
    print("="*60)
    
    # Demographics
    print(f"\nTotal Patients: {len(dm)}")
    print(f"Mean Age: {dm['AGE'].mean():.1f} years")
    print(f"Age Range: {dm['AGE'].min()}-{dm['AGE'].max()}")
    
    # Molecular subtypes
    print("\nMolecular Subtypes:")
    mi_pivot = mi.pivot_table(
        index='USUBJID',
        columns='MITESTCD',
        values='MISTRESC',
        aggfunc='first'
    )
    
    # Calcular subtipos
    subtypes = classify_molecular_subtypes(mi_pivot)
    for subtype, count in subtypes.items():
        pct = (count / len(dm)) * 100
        print(f"  {subtype}: {count} ({pct:.1f}%)")
    
    # Biomarcadores
    print("\nBiomarker Status:")
    for marker in ['ERSTAT', 'PRSTAT', 'HER2STAT']:
        if marker in mi_pivot.columns:
            positive = (mi_pivot[marker] == 'POSITIVE').sum()
            total = mi_pivot[marker].notna().sum()
            pct = (positive / total) * 100 if total > 0 else 0
            print(f"  {marker} Positive: {positive}/{total} ({pct:.1f}%)")
    
    # Estadificación
    tu = sdtm_data['TU']
    if 'TUSTRESC' in tu.columns:
        print("\nStage Distribution:")
        stage_counts = tu[tu['TUTESTCD'] == 'STAGE']['TUSTRESC'].value_counts()
        for stage, count in stage_counts.items():
            pct = (count / len(dm)) * 100
            print(f"  {stage}: {count} ({pct:.1f}%)")
    
    print("="*60)


def classify_molecular_subtypes(mi_pivot):
    """
    Clasifica pacientes en subtipos moleculares
    """
    subtypes = {
        'Luminal A': 0,
        'Luminal B (HER2-)': 0,
        'Luminal B (HER2+)': 0,
        'HER2-enriched': 0,
        'Triple Negative': 0,
        'Unknown': 0
    }
    
    for idx, row in mi_pivot.iterrows():
        er = row.get('ERSTAT', '')
        pr = row.get('PRSTAT', '')
        her2 = row.get('HER2STAT', '')
        ki67 = row.get('KI67', None)
        
        if er == 'POSITIVE' and her2 == 'NEGATIVE':
            if ki67 and float(ki67) < 14 and pr == 'POSITIVE':
                subtypes['Luminal A'] += 1
            else:
                subtypes['Luminal B (HER2-)'] += 1
        elif er == 'POSITIVE' and her2 == 'POSITIVE':
            subtypes['Luminal B (HER2+)'] += 1
        elif er == 'NEGATIVE' and pr == 'NEGATIVE' and her2 == 'POSITIVE':
            subtypes['HER2-enriched'] += 1
        elif er == 'NEGATIVE' and pr == 'NEGATIVE' and her2 == 'NEGATIVE':
            subtypes['Triple Negative'] += 1
        else:
            subtypes['Unknown'] += 1
    
    return subtypes
```

---

## Resumen de Cambios Necesarios

### ✅ **Cambios Esenciales:**

1. **Base de Datos OMOP:**
   - ✅ Instalar extensión oncológica (tablas EPISODE, EPISODE_EVENT)
   - ✅ Vocabularios adicionales (ICD-O-3, HemOnc, NAACCR)
   - ✅ Asegurar measurement.modifier_concept_id existe

2. **Código ETL:**
   - ✅ Nuevo extractor: `OMOPOncologyExtractor`
   - ✅ Nuevos transformers: `TUTransformer`, `MITransformer`, `TRTransformer`, `GFTransformer`
   - ✅ Lógica de identificación de regímenes
   - ✅ Lógica de episodios de enfermedad

3. **Configuración:**
   - ✅ Archivo específico: `breast_cancer_config.yaml`
   - ✅ Mapeos de biomarcadores
   - ✅ Definiciones de subtipos moleculares
   - ✅ Patrones de regímenes de quimioterapia

4. **Validación:**
   - ✅ Reglas específicas para dominios oncológicos
   - ✅ Verificación de biomarcadores requeridos
   - ✅ Consistencia de subtipos moleculares

### 📊 **Dominios SDTM Adicionales:**

- **TU** - Tumor Identification
- **TR** - Tumor Results  
- **RS** - Disease Response
- **MI** - Microscopic Findings
- **GF** - Genetic Findings
- **DD** - Death Details

### 🧬 **Datos Únicos de Cáncer de Mama:**

- Receptores hormonales (ER, PR)
- HER2 status (IHC y FISH)
- Ki-67
- Mutaciones BRCA1/BRCA2
- Subtipos moleculares
- Estadificación TNM
- Regímenes específicos (AC, TCH, etc.)

---

## Recursos Adicionales

### Lecturas Recomendadas

1. **Belenkaya et al. (2021)** - "Extending the OMOP CDM for Observational Cancer Research"
   - DOI: 10.1200/CCI.20.00079
   - JCO Clinical Cancer Informatics

2. **Frid et al. (2023)** - "Evaluation of OMOP CDM for breast cancer use case"
   - DOI: 10.1016/j.jbi.2023.104505
   - Journal of Biomedical Informatics

3. **OHDSI Oncology Working Group**
   - https://ohdsi.github.io/OncologyWG/

4. **AJCC Cancer Staging Manual, 8th Edition**
   - Breast cancer staging criteria

### Herramientas

- **OHDSI ATLAS:** Cohort definition
- **HemOnc Regimen Browser:** Chemotherapy regimens
- **cBioPortal:** Genomic data visualization

---

## Conclusión

El ETL para cáncer de mama requiere:

1. **Extensión Oncológica OMOP** instalada
2. **Dominios SDTM adicionales** (TU, TR, MI, GF, RS, DD)
3. **Lógica especializada** para biomarcadores y regímenes
4. **Episodios** para representar la jornada del paciente
5. **Vocabularios específicos** (ICD-O-3, HemOnc, NAACCR)

Con estas modificaciones, el ETL puede manejar de manera comprehensiva datos de cáncer de mama desde OMOP-CDM a CDISC SDTM/ADaM, capturando toda la complejidad de biomarcadores, estadificación, tratamientos y resultados específicos de esta enfermedad.

---

**Versión:** 1.0  
**Fecha:** Enero 2026  
**Basado en:** OMOP CDM v5.4 Oncology Extension, CDISC SDTM v3.4
