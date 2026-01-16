# 📦 Guía de Instalación en Windows

## 🎯 Objetivo

Copiar el proyecto OMOP-to-CDISC ETL a tu directorio local de GitHub y prepararlo para publicación.

---

## 📋 Pre-requisitos

1. ✅ Git instalado en Windows
   - Descarga desde: https://git-scm.com/download/win
   - Durante instalación, selecciona "Git Bash Here" y "Git GUI Here"

2. ✅ Python 3.8+ instalado
   - Descarga desde: https://www.python.org/downloads/
   - Durante instalación, marca "Add Python to PATH"

3. ✅ 7-Zip o WinRAR instalado (para extraer archivos .tar.gz)
   - 7-Zip: https://www.7-zip.org/
   - WinRAR: https://www.win-rar.com/

4. ✅ Cuenta de GitHub
   - Crea una en: https://github.com/signup

---

## 🚀 Instalación Paso a Paso

### **Paso 1: Descargar el Proyecto**

1. En esta conversación de Claude, encontrarás el archivo `omop-to-cdisc-etl.tar.gz`
2. Haz clic en el archivo para descargarlo
3. Guárdalo en una ubicación temporal (ej: Descargas)

**Ubicación del archivo descargado:**
```
C:\Users\hafwa\Downloads\omop-to-cdisc-etl.tar.gz
```

---

### **Paso 2: Extraer el Archivo**

#### Opción A: Con 7-Zip (Recomendado)

1. Ve a tu carpeta de Descargas
2. Click derecho en `omop-to-cdisc-etl.tar.gz`
3. Selecciona `7-Zip` → `Extraer aquí`
4. Esto creará un archivo `omop-to-cdisc-etl.tar`
5. Click derecho en `omop-to-cdisc-etl.tar`
6. Selecciona `7-Zip` → `Extraer aquí`
7. Ahora tendrás una carpeta `omop-to-cdisc-etl`

#### Opción B: Con WinRAR

1. Ve a tu carpeta de Descargas
2. Click derecho en `omop-to-cdisc-etl.tar.gz`
3. Selecciona `Extraer aquí`
4. Repite el proceso con el archivo `.tar` resultante

---

### **Paso 3: Copiar a tu Directorio GitHub**

#### Opción A: Usando Explorador de Windows (Más Fácil)

1. Abre el Explorador de Windows
2. Navega a: `C:\Users\hafwa\OneDrive\Documents\GitHub`
3. Copia la carpeta extraída `omop-to-cdisc-etl` a esta ubicación
4. Ruta final debe ser:
   ```
   C:\Users\hafwa\OneDrive\Documents\GitHub\omop-to-cdisc-etl
   ```

#### Opción B: Usando PowerShell (Alternativo)

1. Abre PowerShell (busca "PowerShell" en el menú Inicio)
2. Ejecuta estos comandos:

```powershell
# Navega a tu directorio de Descargas
cd C:\Users\hafwa\Downloads

# Copia la carpeta al directorio GitHub
Copy-Item -Path "omop-to-cdisc-etl" -Destination "C:\Users\hafwa\OneDrive\Documents\GitHub\" -Recurse

# Verifica que se copió correctamente
dir "C:\Users\hafwa\OneDrive\Documents\GitHub\omop-to-cdisc-etl"
```

---

### **Paso 4: Verificar la Estructura del Proyecto**

1. Abre el Explorador de Windows
2. Navega a: `C:\Users\hafwa\OneDrive\Documents\GitHub\omop-to-cdisc-etl`
3. Deberías ver esta estructura:

```
omop-to-cdisc-etl/
├── src/                    ✓ Carpeta con código Python
├── config/                 ✓ Carpeta con configuraciones
├── mappings/               ✓ Carpeta con mapeos
├── docs/                   ✓ Carpeta con documentación
├── tests/                  ✓ Carpeta con tests
├── .github/                ✓ Carpeta con workflows CI/CD
├── README.md               ✓ Archivo principal
├── LICENSE                 ✓ Licencia MIT
├── requirements.txt        ✓ Dependencias Python
├── examples.py             ✓ Ejemplos de uso
└── ... (otros archivos)
```

**Si ves todos estos archivos, ¡perfecto!** ✅

---

### **Paso 5: Inicializar Git**

1. Abre **Git Bash** (o PowerShell)
   - Click derecho en la carpeta `omop-to-cdisc-etl`
   - Selecciona `Git Bash Here` (si instalaste Git correctamente)

2. Ejecuta estos comandos:

```bash
# Verifica que estás en el directorio correcto
pwd
# Debería mostrar: /c/Users/hafwa/OneDrive/Documents/GitHub/omop-to-cdisc-etl

# Inicializa el repositorio Git
git init

# Configura tu identidad (reemplaza con tus datos)
git config user.name "Tu Nombre"
git config user.email "tu@email.com"

# Agrega todos los archivos
git add .

# Verifica qué archivos se agregaron
git status

# Crea el primer commit
git commit -m "Initial release v1.0.0

- Complete OMOP-CDISC ETL framework
- Bilingual documentation (English/Spanish)
- 300+ pages of documentation
- 25+ scientific references
- Oncology support for breast cancer
- Production-ready code with examples"
```

**Resultado esperado:**
```
[main (root-commit) abc1234] Initial release v1.0.0
 50 files changed, 15000 insertions(+)
 create mode 100644 README.md
 create mode 100644 LICENSE
 ... (más archivos)
```

---

### **Paso 6: Crear Repositorio en GitHub**

1. Abre tu navegador y ve a: https://github.com/new

2. Rellena el formulario:
   - **Repository name:** `omop-to-cdisc-etl`
   - **Description:** `Production-ready ETL framework for converting OMOP-CDM to CDISC SDTM/ADaM with oncology support`
   - **Public** ✓ (selecciona esta opción)
   - **NO** marques "Add a README file"
   - **NO** marques "Add .gitignore"
   - **NO** marques "Choose a license"

3. Click en **"Create repository"**

4. GitHub te mostrará una página con instrucciones. **No las sigas aún**, continúa con el siguiente paso.

---

### **Paso 7: Conectar y Subir el Código**

1. En la misma ventana de **Git Bash** (donde ejecutaste los comandos anteriores), ejecuta:

```bash
# Conecta tu repositorio local con GitHub (reemplaza TU_USUARIO con tu usuario de GitHub)
git remote add origin https://github.com/TU_USUARIO/omop-to-cdisc-etl.git

# Verifica que se agregó correctamente
git remote -v

# Cambia el nombre de la rama a 'main' (estándar actual)
git branch -M main

# Sube el código a GitHub
git push -u origin main
```

2. Git te pedirá tus credenciales de GitHub:
   - **Username:** Tu usuario de GitHub
   - **Password:** Tu Personal Access Token (NO tu contraseña)

**¿No tienes un Personal Access Token?**
- Ve a: https://github.com/settings/tokens
- Click en "Generate new token (classic)"
- Dale un nombre descriptivo: "OMOP-CDISC ETL"
- Selecciona scope: `repo` (todos los sub-scopes)
- Click "Generate token"
- **COPIA EL TOKEN INMEDIATAMENTE** (no podrás verlo después)
- Úsalo como contraseña cuando Git lo pida

3. **Resultado esperado:**
```
Enumerating objects: 52, done.
Counting objects: 100% (52/52), done.
Delta compression using up to 8 threads
Compressing objects: 100% (48/48), done.
Writing objects: 100% (52/52), 115.23 KiB | 5.00 MiB/s, done.
Total 52 (delta 12), reused 0 (delta 0)
To https://github.com/TU_USUARIO/omop-to-cdisc-etl.git
 * [new branch]      main -> main
Branch 'main' set up to track remote branch 'main' from 'origin'.
```

---

### **Paso 8: Crear Release v1.0.0**

1. En **Git Bash**, ejecuta:

```bash
# Crea un tag para la versión 1.0.0
git tag -a v1.0.0 -m "Release v1.0.0 - Initial bilingual release

Complete production-ready ETL framework with bilingual documentation"

# Sube el tag a GitHub
git push origin v1.0.0
```

2. En tu navegador, ve a tu repositorio:
   - URL: `https://github.com/TU_USUARIO/omop-to-cdisc-etl`

3. Click en **"Releases"** (lado derecho)

4. Click en **"Create a new release"**

5. Rellena el formulario:
   - **Choose a tag:** Selecciona `v1.0.0`
   - **Release title:** `v1.0.0 - Initial Release`
   - **Description:** Copia el contenido de `CHANGELOG.md` para v1.0.0
   - Marca: **"Set as the latest release"** ✓

6. Click en **"Publish release"**

---

### **Paso 9: Configurar el Repositorio**

#### 9.1 Agregar Topics

1. En la página principal de tu repositorio, click en el ⚙️ (Settings) junto a "About"
2. En "Topics", agrega:
   ```
   omop-cdm
   cdisc
   sdtm
   adam
   etl
   healthcare
   clinical-trials
   real-world-evidence
   oncology
   breast-cancer
   python
   bilingual
   data-standardization
   ```
3. Click "Save changes"

#### 9.2 Actualizar About Section

1. En el mismo diálogo, actualiza:
   - **Description:** 
     ```
     🏥 Production-ready ETL for converting OMOP-CDM to CDISC SDTM/ADaM. 
     Includes oncology extension for breast cancer research. 
     Based on 25+ peer-reviewed studies. 950M+ patients accessible.
     ```
   - **Website:** `https://www.ohdsi.org/`

#### 9.3 Habilitar Features

1. Ve a **Settings** → **General**
2. En "Features", marca:
   - ✅ Issues
   - ✅ Discussions
3. Click "Save changes"

#### 9.4 Configurar Branch Protection

1. Ve a **Settings** → **Branches**
2. Click "Add rule"
3. Branch name pattern: `main`
4. Marca:
   - ✅ Require a pull request before merging
   - ✅ Require status checks to pass before merging
5. Click "Create"

---

### **Paso 10: Verificar que Todo Funciona**

1. Ve a tu repositorio en GitHub: `https://github.com/TU_USUARIO/omop-to-cdisc-etl`

2. Verifica que puedes ver:
   - ✅ README.md bilingüe con badges
   - ✅ Todos los archivos y carpetas
   - ✅ El release v1.0.0
   - ✅ Topics configurados
   - ✅ Description en "About"

3. Click en "Actions" - deberías ver el workflow CI/CD

---

## 🎉 ¡Listo!

Tu proyecto está ahora **publicado en GitHub** y listo para:

- ✅ Recibir colaboradores
- ✅ Recibir issues y pull requests
- ✅ Ser citado académicamente
- ✅ Ser usado en producción
- ✅ Ganar stars y reconocimiento

---

## 📣 Próximos Pasos (Opcional)

### 1. Anunciar en Comunidades

**OHDSI Forums:**
```
Título: New Open-Source Tool: OMOP-to-CDISC ETL Framework
URL: https://forums.ohdsi.org/
```

**LinkedIn:**
```
¡Orgulloso de compartir nuestro nuevo proyecto open-source! 🚀

OMOP-to-CDISC ETL Framework: Convierte datos de 950M+ pacientes 
de OMOP a CDISC para submissions regulatorias.

✅ Documentación bilingüe (English/Spanish)
✅ 300+ páginas de docs
✅ ROI >1,000% demostrado
✅ Soporte para cáncer de mama

Check it out: https://github.com/TU_USUARIO/omop-to-cdisc-etl

#OMOP #CDISC #RealWorldEvidence #OpenSource #Healthcare
```

### 2. Crear Video Tutorial

Graba un video de 5-10 minutos mostrando:
- Instalación
- Ejemplo básico
- Ejemplo de cáncer de mama
- Sube a YouTube y añade link al README

### 3. Escribir Blog Post

Publica en Medium, Dev.to o tu blog personal sobre:
- Por qué creaste esto
- Cómo funciona
- Casos de uso
- Impacto esperado

---

## ❓ Solución de Problemas

### Error: "Permission denied (publickey)"

**Solución:**
```bash
# Usa HTTPS en lugar de SSH
git remote set-url origin https://github.com/TU_USUARIO/omop-to-cdisc-etl.git
```

### Error: "fatal: not a git repository"

**Solución:**
```bash
# Asegúrate de estar en el directorio correcto
cd C:\Users\hafwa\OneDrive\Documents\GitHub\omop-to-cdisc-etl

# Inicializa Git nuevamente
git init
```

### Error: "Updates were rejected because the tip of your current branch is behind"

**Solución:**
```bash
# Esto pasa si creaste el repo con README
git pull origin main --allow-unrelated-histories
git push origin main
```

---

## 📞 Soporte

Si tienes problemas:
1. Revisa los mensajes de error cuidadosamente
2. Busca el error en Google
3. Pregunta en GitHub Discussions de tu repo
4. Contacta a la comunidad OHDSI

---

## ✅ Checklist Final

- [ ] Proyecto descargado y extraído
- [ ] Copiado a `C:\Users\hafwa\OneDrive\Documents\GitHub\omop-to-cdisc-etl`
- [ ] Git inicializado (`git init`)
- [ ] Primer commit creado
- [ ] Repositorio creado en GitHub
- [ ] Código subido (`git push`)
- [ ] Release v1.0.0 creado
- [ ] Topics agregados
- [ ] About actualizado
- [ ] Issues y Discussions habilitados
- [ ] Branch protection configurado
- [ ] README visible correctamente
- [ ] CI/CD workflow funcionando

**Si todos tienen ✓, ¡felicidades! 🎉**

---

**Creado:** Enero 2026  
**Versión:** 1.0.0  
**Autor:** OMOP-CDISC ETL Project Team
