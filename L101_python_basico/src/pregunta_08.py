import gzip


def pregunta_08():
    """
    Repita la pregunta 7, pero ahora cada lista de letras debe contener cada
    letra una sola vez y estar ordenada alfabéticamente. Retorne una lista de
    tuplas `(valor, letras)` ordenada por el valor.

    Ejemplo del formato de la respuesta:

        [(0, ["C"]), (1, ["B", "E"]), (2, ["A", "E"]), ...]
    """
    groups = {}
    with gzip.open("data/data.csv.gz", "rt", encoding="utf-8") as file:
        for line in file:
            columns = line.strip().split("\t")
            if columns[0] == "letter":
                continue
            letter = columns[0]
            value = int(columns[1])
            if value in groups:
                if letter not in groups[value]:
                    groups[value].append(letter)
            else:
                groups[value] = [letter]

    result = []
    for value in sorted(groups):
        result.append((value, sorted(groups[value])))

    return result