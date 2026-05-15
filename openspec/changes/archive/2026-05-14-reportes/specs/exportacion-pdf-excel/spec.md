# Exportación PDF/Excel Specification

## Purpose

Exportación de reportes a PDF (ReportLab) y Excel (openpyxl). Cubre RF#14.

## Requirements

### RQ-E01: Exportar a PDF (RF#14)

El sistema MUST generar PDF descargable con datos del reporte usando ReportLab. MUST incluir tabla de resultados y fecha de generación.

#### Scenario: Descarga PDF exitosa

- GIVEN reporte consolidado generado con datos
- WHEN POST `/reportes/exportar` con formato=pdf
- THEN retorna Content-Type application/pdf
- AND el PDF contiene tabla con resultados, encabezados y fecha de generación

#### Scenario: PDF sin datos

- GIVEN reporte sin resultados
- WHEN POST `/reportes/exportar` con formato=pdf
- THEN retorna PDF con mensaje "Sin datos para exportar"

### RQ-E02: Exportar a Excel (RF#14)

El sistema MUST generar archivo .xlsx descargable con datos crudos usando openpyxl. MUST incluir fila de encabezados con nombre de columna.

#### Scenario: Descarga Excel exitosa

- GIVEN reporte consolidado generado con datos
- WHEN POST `/reportes/exportar` con formato=xlsx
- THEN retorna Content-Type application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
- AND el Excel contiene hoja con encabezados: Aspecto, Dimensión, Importancia, Satisfacción, Brecha

#### Scenario: Excel con filtros aplicados

- GIVEN reporte filtrado por cliente específico
- WHEN POST `/reportes/exportar` con formato=xlsx
- THEN los datos exportados corresponden únicamente a los filtros aplicados en pantalla

### RQ-E03: Protección de exportación

La ruta de exportación MUST requerir autenticación.

#### Scenario: Exportación sin autenticar

- GIVEN usuario NO autenticado
- WHEN POST `/reportes/exportar`
- THEN redirige a `/login?next=/reportes`
