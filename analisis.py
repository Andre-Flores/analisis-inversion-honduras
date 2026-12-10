from pathlib import Path
import re
import unicodedata
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

# Archivos del proyecto
CARPETA = Path(__file__).resolve().parent
ARCHIVO_ENTRADA = CARPETA / "Inversion2019.csv"
CARPETA_SALIDA = CARPETA / "resultados"
ARCHIVO_SALIDA = CARPETA_SALIDA / "datos_limpios.csv"
ARCHIVO_CONSOLIDADO = CARPETA_SALIDA / "proyectos_consolidados.csv"
ARCHIVO_TOTALES_SECTOR = CARPETA_SALIDA / "totales_por_sector_departamento.csv"
ARCHIVO_RESPUESTA = CARPETA_SALIDA / "respuesta_por_departamento.csv"
ARCHIVO_GRAFICO = CARPETA_SALIDA / "comparacion_inversion_por_departamento.png"


def normalizar_texto(texto):
    if pd.isna(texto):
        return pd.NA

    texto = unicodedata.normalize("NFKD", str(texto))
    texto = "".join(letra for letra in texto if not unicodedata.combining(letra))
    texto = re.sub(r"\s+", " ", texto).strip().upper()
    return texto


datos = pd.read_csv(ARCHIVO_ENTRADA, encoding="utf-8-sig", dtype=str)

# Estandarizar nombres de columnas
datos.columns = [str(columna).strip().upper() for columna in datos.columns]

# Convertir MONTO a numero quitando las comas
datos["MONTO"] = pd.to_numeric(
    datos["MONTO"].str.replace(",", "", regex=False),
    errors="coerce"
)

filas_iniciales = len(datos)
ceros = int(datos["MONTO"].eq(0).sum())

# Un monto igual a cero se considera nulo y no se conserva.
datos = datos[datos["MONTO"].notna() & datos["MONTO"].ne(0)].copy()

# Normalizar campos para que si tienen tildes o mayusculas coincidan
for columna in ["DEPARTAMENTO", "SECTOR", "PROYECTO"]:
    datos[columna] = datos[columna].map(normalizar_texto)

# Eliminar registros sin datos necesarios para el analisis
datos = datos.dropna(subset=["DEPARTAMENTO", "SECTOR", "PROYECTO"])

# Presentar monto con comas y dos decimales.
datos["MONTO"] = datos["MONTO"].map(lambda monto: f"{monto:,.2f}")

CARPETA_SALIDA.mkdir(exist_ok=True)
datos.to_csv(ARCHIVO_SALIDA, index=False, encoding="utf-8-sig")

print(f"Filas originales: {filas_iniciales}")
print(f"Montos cero tratados como nulos: {ceros}")
print(f"Filas guardadas: {len(datos)}")

# PARTE 2: consolidar proyectos repetidos.
# Las filas con igual departamento, sector, subsector y proyecto se combinan sumando sus montos
datos_limpios = pd.read_csv(ARCHIVO_SALIDA, encoding="utf-8-sig", dtype=str)
datos_limpios["MONTO"] = pd.to_numeric(
    datos_limpios["MONTO"].str.replace(",", "", regex=False),
    errors="coerce"
)

columnas_agrupacion = ["DEPARTAMENTO", "SECTOR", "SUBSECTOR", "PROYECTO"]
proyectos_consolidados = (
    datos_limpios.groupby(columnas_agrupacion, as_index=False, dropna=False)["MONTO"]
    .sum()
)

# Volver a mostrar el monto con comas y dos decimales.
proyectos_consolidados["MONTO"] = proyectos_consolidados["MONTO"].map(
    lambda monto: f"{monto:,.2f}"
)
proyectos_consolidados.to_csv(ARCHIVO_CONSOLIDADO, index=False, encoding="utf-8-sig")

print(f"Filas limpias agrupadas: {len(datos_limpios)}")
print(f"Proyectos/grupos consolidados: {len(proyectos_consolidados)}")


# PARTE 3: calcular la inversion total de cada sector por dep
datos_consolidados = pd.read_csv(
    ARCHIVO_CONSOLIDADO,
    encoding="utf-8-sig",
    dtype=str
)
datos_consolidados["MONTO"] = pd.to_numeric(
    datos_consolidados["MONTO"].str.replace(",", "", regex=False),
    errors="coerce"
)

totales_sector = (
    datos_consolidados.groupby(
        ["DEPARTAMENTO", "SECTOR"],
        as_index=False
    )["MONTO"]
    .sum()
    .rename(columns={"MONTO": "MONTO_TOTAL"})
)

# Guardar el total de todos los sectores para cada departamento
totales_sector["MONTO_TOTAL"] = totales_sector["MONTO_TOTAL"].map(
    lambda monto: f"{monto:,.2f}"
)
totales_sector.to_csv(
    ARCHIVO_TOTALES_SECTOR,
    index=False,
    encoding="utf-8-sig"
)

# Comparar los totales dentro de cada departamento
maximo_por_departamento = (
    totales_sector.assign(
        MONTO_NUM=pd.to_numeric(
            totales_sector["MONTO_TOTAL"].str.replace(",", "", regex=False)
        )
    )
    .groupby("DEPARTAMENTO")["MONTO_NUM"]
    .transform("max")
)
minimo_por_departamento = (
    totales_sector.assign(
        MONTO_NUM=pd.to_numeric(
            totales_sector["MONTO_TOTAL"].str.replace(",", "", regex=False)
        )
    )
    .groupby("DEPARTAMENTO")["MONTO_NUM"]
    .transform("min")
)
montos_numericos = pd.to_numeric(
    totales_sector["MONTO_TOTAL"].str.replace(",", "", regex=False)
)

sectores_mayores = totales_sector.loc[
    montos_numericos.eq(maximo_por_departamento)
].copy()
sectores_mayores["TIPO"] = "Mayor inversión"
sectores_menores = totales_sector.loc[
    montos_numericos.eq(minimo_por_departamento)
].copy()
sectores_menores["TIPO"] = "Menor inversión"

respuesta = pd.concat([sectores_mayores, sectores_menores], ignore_index=True)
respuesta = respuesta[["DEPARTAMENTO", "TIPO", "SECTOR", "MONTO_TOTAL"]]
respuesta = respuesta.sort_values(["DEPARTAMENTO", "TIPO"])
respuesta.to_csv(ARCHIVO_RESPUESTA, index=False, encoding="utf-8-sig")


# PARTE 4: grafico de barras por departamento
# Una barra muestra el sector de mayor inversion y la otra el de menor.
datos_grafico = respuesta.copy()
datos_grafico["MONTO_NUM"] = pd.to_numeric(
    datos_grafico["MONTO_TOTAL"].str.replace(",", "", regex=False),
    errors="coerce"
)
tabla_grafico = datos_grafico.pivot_table(
    index="DEPARTAMENTO",
    columns="TIPO",
    values="MONTO_NUM",
    aggfunc="max"
)
tabla_sectores = datos_grafico.pivot_table(
    index="DEPARTAMENTO",
    columns="TIPO",
    values="SECTOR",
    aggfunc=lambda sectores: ", ".join(sectores.astype(str).drop_duplicates())
)
tabla_grafico = tabla_grafico.sort_index()
tabla_sectores = tabla_sectores.reindex(tabla_grafico.index)

posiciones = range(len(tabla_grafico))
ancho_barra = 0.38
figura, eje = plt.subplots(figsize=(20, 10))

barras_mayor = eje.bar(
    [posicion - ancho_barra / 2 for posicion in posiciones],
    tabla_grafico["Mayor inversión"],
    width=ancho_barra,
    label="Sector de mayor inversión",
    color="#168AAD"
)
barras_menor = eje.bar(
    [posicion + ancho_barra / 2 for posicion in posiciones],
    tabla_grafico["Menor inversión"],
    width=ancho_barra,
    label="Sector de menor inversión",
    color="#F4A261"
)

rotulos_mayor = [
    f"{sector} | {monto:,.2f}"
    for sector, monto in zip(
        tabla_sectores["Mayor inversión"],
        tabla_grafico["Mayor inversión"]
    )
]
rotulos_menor = [
    f"{sector} | {monto:,.2f}"
    for sector, monto in zip(
        tabla_sectores["Menor inversión"],
        tabla_grafico["Menor inversión"]
    )
]
eje.bar_label(
    barras_mayor,
    labels=rotulos_mayor,
    padding=3,
    fontsize=5.5,
    rotation=90
)
eje.bar_label(
    barras_menor,
    labels=rotulos_menor,
    padding=3,
    fontsize=5.5,
    rotation=90
)

eje.set_xticks(list(posiciones))
eje.set_xticklabels(tabla_grafico.index, rotation=55, ha="right")
eje.set_xlabel("Departamentos")
eje.set_ylabel("Monto LPS.")
eje.set_title("Inversión por departamento: sectores con mayor y menor monto")
eje.yaxis.set_major_formatter(
    FuncFormatter(lambda monto, posicion: f"{monto:,.0f}")
)
eje.legend(loc="upper right")
eje.grid(axis="y", alpha=0.25)
eje.set_axisbelow(True)
eje.set_ylim(top=tabla_grafico.to_numpy().max() * 1.5)
figura.tight_layout()
figura.savefig(ARCHIVO_GRAFICO, dpi=200, bbox_inches="tight")
plt.close(figura)

print(f"Grafico creado exitosamente")

