import csv
import gzip
import json
import os
import re


REQUIRED_COLUMNS = [
    "supplier_id",
    "supplier",
    "country",
    "city",
    "purchase_date",
    "amount",
    "discount",
    "weight",
    "units",
    "unit_price",
    "contact_email",
]


def main():
    """
    Antes de limpiar o analizar un conjunto de datos, un analista debe
    documentar qué problemas tiene. En este laboratorio usted no va a limpiar
    `data/ventas.csv.gz`: va a construir un reporte de calidad que deje evidencia
    de sus problemas, tal como están en el archivo.

    Lea `data/ventas.csv.gz` sin modificar sus valores. Para trabajar con los
    encabezados, normalícelos: páselos a minúsculas, elimine los espacios al
    inicio y al final (y cualquier marca BOM) y reemplace los espacios
    internos por `_`. Las columnas requeridas son `supplier_id`, `supplier`,
    `country`, `city`, `purchase_date`, `amount`, `discount`, `weight`,
    `units`, `unit_price` y `contact_email`.

    Escriba el reporte en `submission/data_quality_report.json` con estas
    claves:

    - `row_count`: cantidad de filas de datos.
    - `column_count`: cantidad de columnas.
    - `missing_required_columns`: lista ordenada de columnas requeridas que no
      están en el archivo.
    - `unexpected_columns`: lista ordenada de columnas del archivo que no son
      requeridas.
    - `duplicate_row_count`: cantidad de filas idénticas a una fila anterior.
    - `duplicate_supplier_id_row_count`: cantidad de filas cuyo `supplier_id`
      aparece más de una vez (cuente todas esas filas, no solo las
      repetidas).
    - `missing_value_count_by_column`: diccionario con la cantidad de valores
      faltantes de cada columna. Considere faltantes las celdas vacías y las
      que contienen `N/A`.
    - `invalid_email_count`: cantidad de valores de `contact_email` que no
      tienen la forma `usuario@dominio.extension`.
    - `invalid_unit_count`: cantidad de valores numéricos de `units` que no son
      enteros positivos. Los valores faltantes no se cuentan aquí.
    - `country_values`: lista ordenada de los valores distintos de `country`,
      escritos exactamente como aparecen en el archivo.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "row_count": 103,
          "column_count": 11,
          "missing_required_columns": [],
          ...
          "country_values": [" Colombia ", "CO", ...]
        }
    """
    with gzip.open("data/ventas.csv.gz", "rt", encoding="utf-8") as file:
        reader = csv.reader(file)
        raw_headers = next(reader)
        rows = list(reader)

    headers = []
    for col in raw_headers:
        clean_col = col.lstrip("\ufeff").strip().lower()
        clean_col = "_".join(clean_col.split())
        headers.append(clean_col)

    missing_required_columns = sorted(
        [col for col in REQUIRED_COLUMNS if col not in headers]
    )
    unexpected_columns = sorted(
        [col for col in headers if col not in REQUIRED_COLUMNS]
    )

    seen_rows = set()
    duplicate_row_count = 0
    for row in rows:
        row_tuple = tuple(row)
        if row_tuple in seen_rows:
            duplicate_row_count += 1
        else:
            seen_rows.add(row_tuple)

    missing_value_count_by_column = {}
    for col in headers:
        missing_value_count_by_column[col] = 0

    supplier_id_counts = {}
    invalid_email_count = 0
    invalid_unit_count = 0
    country_values = set()

    email_pattern = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

    for row in rows:
        row_dict = {}
        for i in range(len(headers)):
            row_dict[headers[i]] = row[i]

        for col in headers:
            val = row_dict[col]
            if val.strip() == "" or val.strip() == "N/A":
                missing_value_count_by_column[col] += 1

        if "supplier_id" in row_dict:
            supplier_id = row_dict["supplier_id"]
            if supplier_id.strip() != "" and supplier_id.strip() != "N/A":
                if supplier_id in supplier_id_counts:
                    supplier_id_counts[supplier_id] += 1
                else:
                    supplier_id_counts[supplier_id] = 1

        if "contact_email" in row_dict:
            email = row_dict["contact_email"].strip()
            if not email_pattern.match(email):
                invalid_email_count += 1

        if "units" in row_dict:
            unit_str = row_dict["units"].strip()
            if unit_str != "" and unit_str != "N/A":
                try:
                    unit_val = float(unit_str)
                    if unit_val <= 0 or not unit_val.is_integer():
                        invalid_unit_count += 1
                except ValueError:
                    pass

        if "country" in row_dict:
            country = row_dict["country"]
            if country.strip() != "" and country.strip() != "N/A":
                country_values.add(country)

    duplicate_supplier_id_row_count = 0
    for count in supplier_id_counts.values():
        if count > 1:
            duplicate_supplier_id_row_count += count

    report = {
        "row_count": len(rows),
        "column_count": len(headers),
        "missing_required_columns": missing_required_columns,
        "unexpected_columns": unexpected_columns,
        "duplicate_row_count": duplicate_row_count,
        "duplicate_supplier_id_row_count": duplicate_supplier_id_row_count,
        "missing_value_count_by_column": missing_value_count_by_column,
        "invalid_email_count": invalid_email_count,
        "invalid_unit_count": invalid_unit_count,
        "country_values": sorted(country_values),
    }

    os.makedirs("submission", exist_ok=True)
    with open("submission/data_quality_report.json", "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    return report