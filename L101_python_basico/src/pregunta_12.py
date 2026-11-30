import gzip


def pregunta_12():
    """
    Para cada letra de la primera columna (`letter`), sume todos los valores
    numéricos de los pares `clave:valor` de la quinta columna (`metrics`).
    Retorne un diccionario `{letra: suma}` con las letras en orden alfabético.

    Ejemplo del formato de la respuesta:

        {"A": 177, "B": 187, "C": 114, ...}
    """
    totals = {}
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as file:
        for line in file:
            columns = line.strip().split("\t")
            if columns[0] == "letter":
                continue
            letter = columns[0]
            pairs = columns[4].split(",")
            row_total = 0
            for pair in pairs:
                row_total += int(pair.split(":")[1])

            if letter in totals:
                totals[letter] += row_total
            else:
                totals[letter] = row_total

    result = {}
    for letter in sorted(totals):
        result[letter] = totals[letter]

    return result