import os
import numpy as np
import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una entidad pública recibe peticiones, quejas, reclamos y sugerencias
    (PQRS) por dos canales, la página web y las cartas, y la ley le da 15 días
    hábiles para responder cada una. Su tarea es medir si la entidad cumple
    ese plazo.

    Los archivos `data/historical_requests_web.csv.gz` y
    `data/historical_requests_letter.csv.gz` tienen una fila por solicitud
    recibida entre 2016 y 2021 por cada canal, con su identificador
    (`record_id`), la fecha de entrada (`in_date`), el día de la semana de
    entrada (`day_name`) y la fecha de respuesta (`out_date`). Si `out_date`
    está vacía, la solicitud todavía no ha sido respondida.

    Tenga en cuenta lo siguiente:

    - Algunas solicitudes aparecen repetidas: elimine las filas idénticas
      dentro de cada canal, para contar cada solicitud una sola vez. Las
      filas sin `record_id` son solicitudes válidas.
    - Llame `letter` al canal de las cartas y `web` al de la página web.
    - Los días hábiles de respuesta son los días de lunes a viernes
      posteriores a la fecha de entrada, hasta la fecha de respuesta
      incluida. Por ejemplo, una solicitud que entra un viernes y se responde
      el lunes siguiente tardó 1 día hábil. No considere los festivos.
    - Los días calendario de respuesta son la diferencia entre la fecha de
      respuesta y la de entrada.
    - Una solicitud cumple el plazo si fue respondida en 15 días hábiles o
      menos. Una solicitud pendiente no ha cumplido el plazo.
    - `on_time_rate` es la proporción de solicitudes que cumplen el plazo,
      sobre el total de solicitudes, incluidas las pendientes.
    - Las medianas de días se calculan solamente con las solicitudes
      respondidas.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `channel_summary.csv`, con una fila por canal, en orden alfabético:
       `channel`, `requests`, `answered`, `pending`,
       `median_business_days` y `on_time_rate`.

    2. `yearly_summary.csv`, con una fila por año de entrada y canal,
       ordenada por año y luego por canal: `year`, `channel`, `requests`,
       `pending` y `on_time_rate`.

    3. `entry_day_summary.csv`, con una fila por día de entrada, de lunes a
       domingo, con los dos canales juntos: `day_name`, `requests`,
       `median_calendar_days` y `median_business_days`.

    Observe en el tercer archivo cómo cambia la lectura del tiempo de
    respuesta según se cuenten días calendario o días hábiles.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `channel_summary.csv`:

        channel,requests,answered,pending,median_business_days,on_time_rate
        letter,28138,...
        ...
    """
    letter_df = pd.read_csv("data/historical_requests_letter.csv.gz").drop_duplicates()
    letter_df["channel"] = "letter"

    web_df = pd.read_csv("data/historical_requests_web.csv.gz").drop_duplicates()
    web_df["channel"] = "web"

    df = pd.concat([letter_df, web_df], ignore_index=True)

    df["in_date"] = pd.to_datetime(df["in_date"])
    df["out_date"] = pd.to_datetime(df["out_date"])
    df["year"] = df["in_date"].dt.year
    df["day_num"] = df["in_date"].dt.dayofweek

    answered_mask = df["out_date"].notna()
    df["answered"] = answered_mask
    df["pending"] = ~answered_mask
    df["calendar_days"] = (df["out_date"] - df["in_date"]).dt.days

    in_dates = (
        df.loc[answered_mask, "in_date"] + pd.Timedelta(days=1)
    ).values.astype("datetime64[D]")
    out_dates = (
        df.loc[answered_mask, "out_date"] + pd.Timedelta(days=1)
    ).values.astype("datetime64[D]")

    df["business_days"] = np.nan
    df.loc[answered_mask, "business_days"] = np.busday_count(in_dates, out_dates)
    df["on_time"] = answered_mask & (df["business_days"] <= 15)

    channel_rows = []
    for channel in sorted(df["channel"].unique()):
        group = df[df["channel"] == channel]
        channel_rows.append(
            {
                "channel": channel,
                "requests": len(group),
                "answered": int(group["answered"].sum()),
                "pending": int(group["pending"].sum()),
                "median_business_days": group["business_days"].median(),
                "on_time_rate": group["on_time"].mean(),
            }
        )
    channel_summary = pd.DataFrame(channel_rows)

    yearly_rows = []
    for (year, channel), group in df.groupby(["year", "channel"]):
        yearly_rows.append(
            {
                "year": int(year),
                "channel": channel,
                "requests": len(group),
                "pending": int(group["pending"].sum()),
                "on_time_rate": group["on_time"].mean(),
            }
        )
    yearly_summary = (
        pd.DataFrame(yearly_rows)
        .sort_values(["year", "channel"])
        .reset_index(drop=True)
    )

    day_rows = []
    for (day_num, day_name), group in df.groupby(["day_num", "day_name"]):
        day_rows.append(
            {
                "day_num": day_num,
                "day_name": day_name,
                "requests": len(group),
                "median_calendar_days": group["calendar_days"].median(),
                "median_business_days": group["business_days"].median(),
            }
        )
    entry_day_summary = (
        pd.DataFrame(day_rows)
        .sort_values("day_num")
        .drop(columns=["day_num"])
        .reset_index(drop=True)
    )

    os.makedirs("submission", exist_ok=True)
    channel_summary.to_csv("submission/channel_summary.csv", index=False)
    yearly_summary.to_csv("submission/yearly_summary.csv", index=False)
    entry_day_summary.to_csv("submission/entry_day_summary.csv", index=False)

    return channel_summary, yearly_summary, entry_day_summary
