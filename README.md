# Análisis de inversión pública por departamento

Este proyecto limpia y analiza datos de proyectos de inversión pública de Honduras. El programa crea archivos CSV con los datos limpios, proyectos consolidados y totales por sector y departamento, además de un gráfico comparativo.

## Requisitos

- Python 3.10 o posterior
- Paquetes de `requirements.txt`

## Cómo ejecutar

1. Instala Python.
2. Abre una terminal en esta carpeta e instala las dependencias:

   ```bash
   python -m pip install pandas matplotlib
   ```

3. Ejecuta el análisis:

   ```bash
   python analisis.py
   ```

Los resultados aparecen en `resultados/`. El archivo de entrada incluido se llama `Inversion2019.csv` porque así lo espera el script; sus registros incluyen datos del ejercicio 2025.

## Fuente y licencia de los datos

El archivo `Inversion2019.csv` proviene del conjunto **Proyectos de Inversión Pública por departamento**, publicado por la Secretaría de Finanzas de Honduras (SEFIN): [ficha y descarga CSV](https://www.sefin.gob.hn/inversion-publica-dataset-3/).

La ficha de SEFIN indica que el conjunto se distribuye bajo **Creative Commons Atribución-CompartirIgual 4.0 Internacional (CC BY-SA 4.0)**. Se conserva esa licencia para el archivo de datos y sus adaptaciones. Se atribuye a SEFIN y se enlaza la fuente. El archivo `LICENCIA_DATOS.txt` registra esta información.

## Licencia del trabajo

La licencia elegida para este trabajo es **Creative Commons Atribución-CompartirIgual 4.0 Internacional (CC BY-SA 4.0)**. El texto completo está en `LICENSE`.

## Justificación y compatibilidad de licencias

Elegí CC BY-SA 4.0 porque permite compartir y adaptar el trabajo si se da atribución y las adaptaciones se mantienen bajo la misma licencia. La ficha oficial de SEFIN indica que los datos de origen ya usan CC BY-SA 4.0, así que la licencia elegida es compatible con la original. La ficha enlazada arriba sirve como evidencia.

