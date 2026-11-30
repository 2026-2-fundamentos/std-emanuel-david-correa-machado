import gzip


def pregunta_03():
    """
    Sume los valores de la segunda columna (`value`) para cada letra de la
    primera columna (`letter`). Retorne una lista de tuplas `(letra, suma)`
    ordenada alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 53), ("B", 36), ("C", 27), ...]
    """
    totals = {}
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as file:
        for line in file:
            columns = line.strip().split("\t")
            if columns[0] == "letter":
                continue
            letter = columns[0]
            value = int(columns[1])
            if letter in totals:
                totals[letter] += value
            else:
                totals[letter] = value

    return sorted(totals.items())