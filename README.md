# Blockchain Cloud Security Research

## Título
Impacto de la tecnología blockchain en la seguridad e integridad de los datos en entornos de computación en la nube de Pacífico Seguros, Lima, 2026.

Proyecto académico independiente, sin acceso a producción ni afiliación institucional implícita.

## Objetivo
Comparar seguridad, integridad y rendimiento de una arquitectura centralizada frente a una arquitectura con registro verificable, utilizando datos sintéticos y condiciones equivalentes.

## Arquitectura y dependencias funcionales

```mermaid
flowchart TD
 A[Script 01: ETL] --> B[JSON normalizado]
 B --> C[Script 02: pruebas]
 C --> D[API Django centralizada]
 C --> E[API Django con cadena hash]
 D --> F[(SQLite)]
 E --> G[(SQLite y registro encadenado)]
 D --> H[CSV de operaciones]
 E --> H
 H --> I[Script 03: análisis]
 I --> J[Excel y gráficos]
```

El laboratorio es un emulador local de una cadena hash, no una blockchain distribuida. No implementa consenso, nodos ni contratos inteligentes. El modelo centralizado no incorpora verificación de integridad independiente; esta elección limita la comparación. Ambos usan el mismo control de acceso HTTP. Los resultados no demuestran superioridad de blockchain real.

## Estructura del repositorio

```text
Blockchain/
├── .github/workflows/   # Automatización local y AWS
├── scripts/            # Tres instrumentos de investigación
├── lab/                # Backend Django y almacenamiento SQLite
├── data/               # Entradas y resultados (no versionados)
│   ├── raw/
│   ├── processed/
│   └── results/
├── reports/            # Excel, CSV y gráficos generados
├── docs/               # Documentación técnica
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

- [Instrumento 01](scripts/01_preparar_dataset.py)
- [Instrumento 02](scripts/02_ejecutar_pruebas.py)
- [Instrumento 03](scripts/03_generar_reporte.py)
- [Alcance y limitaciones](docs/alcance.md)

El archivo `.env.example` es una referencia de configuración; el código lee variables del entorno del sistema, no carga automáticamente un archivo `.env`.

## Instalación
Python 3.11 o 3.12. Desde la raíz:

```sh
python -m venv .venv
```
Windows PowerShell: `.venv\Scripts\Activate.ps1`. Linux: `source .venv/bin/activate`.

```sh
python -m pip install -r requirements.txt
python scripts/01_preparar_dataset.py --records 5000
```

## Ejecución Django
Terminal 1:
```sh
python manage.py runserver 127.0.0.1:8000 --noreload
```
Terminal 2:
```sh
python scripts/02_ejecutar_pruebas.py --mode http --confirm-lab
python scripts/03_generar_reporte.py
```
El modo local (`--mode local`) evita HTTP y no evalúa acceso; permite comprobar ETL, almacenamiento, alteraciones y reportes. No mezclar sus tiempos con los de HTTP. Para prueba rápida usar 100 registros, `--repetitions 1 --security-tests 10 --integrity-tests 10`.

## Instrumentos
01 genera o importa JSON sintético (`--source`), limpia, deduplica y exporta dataset y calidad. 02 registra, consulta, actualiza y prueba acceso sin token y alteraciones controladas. 03 calcula latencia media, P95, TPS funcional, bloqueo y detección, por repetición y promedio de repeticiones; exporta CSV, Excel y PNG. TPS incluye consultas y escrituras, no equivale a TPS de consenso. Las diferencias de tasas se expresan en puntos porcentuales. No se mide capacidad concurrente ni falsos positivos.

## Diagramas funcionales de los instrumentos

Los siguientes diagramas describen el comportamiento del código incluido, no resultados experimentales.

### Instrumento 01 — Preparación del dataset

`01_preparar_dataset.py`

Genera o importa registros JSON, valida los campos, elimina duplicados y comprueba la cantidad solicitada.

```mermaid
flowchart TD
 A([Inicio]) --> B{¿JSON de entrada?}
 B -- Sí --> C[Importar registros]
 B -- No --> D[Generar 5000 registros sintéticos]
 C --> E[Normalizar y validar campos]
 D --> E
 E --> F[Eliminar duplicados y registros inválidos]
 F --> G[Exportar dataset.json y quality.json]
 G --> H{¿Cantidad válida esperada?}
 H -- Sí --> I([Dataset listo])
 H -- No --> J([Corregir entrada y repetir])
```

### Instrumento 02 — Ejecución experimental

`02_ejecutar_pruebas.py`

Ejecuta operaciones equivalentes en los dos modelos y registra tiempos y resultados. El acceso sin token solo se evalúa en modo HTTP.

```mermaid
flowchart TD
 A([Inicio]) --> B[Leer dataset.json y parámetros]
 B --> C{¿Laboratorio confirmado y parámetros válidos?}
 C -- No --> X([Detener y corregir])
 C -- Sí --> D[Seleccionar modo local o HTTP]
 D --> E[Reiniciar entorno centralizado]
 D --> F[Reiniciar entorno con cadena hash]
 E --> G[Registro, consulta y actualización]
 F --> G
 G --> H[Evaluar acceso sin token en HTTP]
 H --> I[Introducir alteraciones y verificar integridad]
 I --> J{¿Repeticiones completas?}
 J -- No --> D
 J -- Sí --> K[Exportar operaciones.csv, escenarios.csv y metadata.json]
 K --> L([Resultados disponibles])
```

### Instrumento 03 — Consolidación y reportes

`03_generar_reporte.py`

Calcula indicadores por repetición y arquitectura, compara sus promedios y exporta reportes. Omite el gráfico de bloqueo si no existen mediciones de acceso.

```mermaid
flowchart TD
 A([Inicio]) --> B[Leer CSV y metadata.json]
 B --> C[Agrupar por arquitectura y repetición]
 C --> D[Calcular latencia media, P95 y TPS]
 C --> E[Calcular bloqueo y detección]
 D --> F[Consolidar promedios y diferencias]
 E --> F
 F --> G[Exportar reporte.xlsx y resumen.csv]
 F --> H[Generar gráficos PNG con datos disponibles]
 G --> I([Reportes listos])
 H --> I
```

### Flujo integrado

```mermaid
flowchart LR
 A[01 · Preparar datos] -->|JSON| B[02 · Ejecutar pruebas]
 B -->|CSV y metadatos| C[03 · Consolidar resultados]
 C --> D[Excel y gráficos PNG]
```

## AWS: arquitectura objetivo, no desplegada
```mermaid
flowchart LR
 A[GitHub Actions: ETL y pruebas] --> B[API HTTPS AWS central]
 A --> C[API HTTPS AWS experimental]
 B --> D[(RDS PostgreSQL)]
 C --> E[(RDS PostgreSQL)]
 C --> F[Contrato Solidity]
 F --> G[Red privada Besu]
 A --> H[CSV y reportes]
```
Se propone ECS o EC2 para APIs, RDS para datos y una red Besu privada para anclar hashes. No se incluyen infraestructura Terraform, contrato ni despliegue AWS. El workflow aws.yml envía el dataset por HTTPS a dos APIs previamente desplegadas, no aprovisiona recursos. Configurar el environment research-lab con variables CENTRAL_BASE_URL y CHAIN_BASE_URL y secreto LAB_TOKEN. Las APIs deben implementar POST reset/, POST records/, GET/PATCH record/{id}/, POST tamper/{id}/ y GET verify/{id}/, relativos a su URL base. La verificación devuelve tampering_detected booleano; tamper devuelve alteration_applied true. Las escrituras blockchain deben esperar confirmación. Restringir endpoints de laboratorio a redes autorizadas y credenciales específicas. No usar producción. El metadata y los gráficos conservan la etiqueta emulador hasta adaptar y verificar la implementación real.

## Pipeline y evidencias
experiment.yml ejecuta una prueba pequeña en Django y publica los reportes como artifacts de GitHub Actions. aws.yml es manual y requiere infraestructura externa. Los resultados se guardan en data/results y reports, excluidos de Git. No publicar datos reales ni secretos. Los valores generados son mediciones del laboratorio, no resultados de Pacífico Seguros.
