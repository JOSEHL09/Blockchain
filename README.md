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
