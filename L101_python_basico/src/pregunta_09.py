import gzip


def pregunta_09():
    """
    Cuente cuántas veces aparece cada clave en la quinta columna (`metrics`)
    de todo el archivo. Retorne un diccionario `{clave: cantidad}` con las
    claves en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"aaa": 13, "bbb": 16, "ccc": 23, ...}
    """
    counts = {}
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as file:
        for line in file:
            columns = line.strip().split("\t")
            if columns[0] == "letter":
                continue
            pairs = columns[4].split(",")
            for pair in pairs:
                key = pair.split(":")[0]
                if key in counts:
                    counts[key] += 1
                else:
                    counts[key] = 1

    result = {}
    for key in sorted(counts):
        result[key] = counts[key]

    return result