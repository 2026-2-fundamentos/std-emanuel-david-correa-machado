import gzip


def pregunta_02():
    """
    Cuente cuántos registros hay para cada letra de la primera columna
    (`letter`). Retorne una lista de tuplas `(letra, cantidad)` ordenada
    alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 8), ("B", 7), ("C", 5), ...]
    """
    counts = {}
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as file:
        for line in file:
            columns = line.strip().split("\t")
            if columns[0] == "letter":
                continue
            letter = columns[0]
            if letter in counts:
                counts[letter] += 1
            else:
                counts[letter] = 1

    return sorted(counts.items())