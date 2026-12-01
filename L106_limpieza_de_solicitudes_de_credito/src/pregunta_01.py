import os
import pandas as pd


COLUMNS = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "estrato",
    "comuna_ciudadano",
    "fecha_de_beneficio",
    "monto_del_credito",
    "línea_credito",
]

TEXT_COLUMNS = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "línea_credito",
]


def clean_text(text):
    text = str(text).lower().replace("_", " ").replace("-", " ")
    return " ".join(text.split())


def clean_amount(amount):
    amount = str(amount).replace("$", "").replace(",", "").replace(" ", "")
    return int(float(amount))


def format_date(date_str):
    parts = str(date_str).strip().replace("-", "/").split("/")
    if len(parts[0]) == 4:
        year, month, day = parts[0], parts[1], parts[2]
    else:
        day, month, year = parts[0], parts[1], parts[2]
    return f"{year}-{month.zfill(2)}-{day.zfill(2)}"


def pregunta_01():
    """
    El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
    un programa de crédito, pero llegó sucio: tiene una columna de índice que
    no pertenece a los datos, registros duplicados, registros incompletos y
    valores que representan lo mismo escritos de formas distintas en los
    campos de texto, las fechas, el estrato y el monto.

    Su tarea es limpiarlo y guardar el resultado en
    `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
    separador y sin el índice de Pandas.

    El archivo limpio debe cumplir lo siguiente:

    - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
      `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
      `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
      orden.
    - Los campos de texto están en minúsculas y sus palabras separadas por
      espacios.
    - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
      separadores de miles.
    - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
      ejemplo `AAAA-MM-DD`.
    - No hay registros incompletos. La única excepción es
      `comuna_ciudadano`: sus valores faltantes son parte de los datos
      originales y deben conservarse.
    - No hay registros duplicados.

    Ejemplo del formato del archivo:

        sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
        femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
        ...
    """
    df = pd.read_csv("data/solicitudes_de_credito.csv.gz", sep=";")
    df = df[COLUMNS].copy()

    required_cols = [col for col in COLUMNS if col != "comuna_ciudadano"]
    df = df.dropna(subset=required_cols)

    for col in TEXT_COLUMNS:
        df[col] = df[col].apply(clean_text)

    df["estrato"] = df["estrato"].astype(int)
    df["monto_del_credito"] = df["monto_del_credito"].apply(clean_amount)
    df["fecha_de_beneficio"] = df["fecha_de_beneficio"].apply(format_date)

    df = df.drop_duplicates()

    os.makedirs("submission", exist_ok=True)
    df.to_csv("submission/solicitudes_de_credito.csv", sep=";", index=False)
