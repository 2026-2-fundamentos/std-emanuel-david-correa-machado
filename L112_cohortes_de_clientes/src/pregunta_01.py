import os
import matplotlib.pyplot as plt
import pandas as pd


def build_cohort_analysis() -> pd.DataFrame:
    """
    Una tienda quiere saber si sus clientes vuelven a comprar después de su
    primera compra. Para responder, agrupe a los clientes en cohortes según
    el mes de su primera compra y mida, mes a mes, qué proporción de cada
    cohorte vuelve a comprar. Use `data/sales.csv.gz`, que tiene una fila por
    orden con su cliente (`CustomerID`) y su fecha (`OrderDate`).

    Use estas definiciones:

    - `cohort_month`: el mes de la primera compra del cliente, escrito como
      `AAAA-MM`.
    - `period_index`: los meses transcurridos desde `cohort_month`; es 0 en el
      mes de la primera compra, 1 en el mes siguiente, y así sucesivamente.
    - `active_customers`: la cantidad de clientes distintos de la cohorte que
      compraron en ese período.
    - `cohort_size`: la cantidad de clientes de la cohorte, es decir, sus
      clientes activos en el período 0.
    - `retention_rate`: `active_customers` sobre `cohort_size`.

    Genere dos archivos en `submission/`:

    1. `cohort_retention.csv`, sin el índice de Pandas, con las columnas
       `cohort_month`, `period_index`, `active_customers`, `cohort_size` y
       `retention_rate`, y una fila por cada combinación cohorte–período
       observada, ordenadas por cohorte y período.

    2. `cohort_retention_heatmap.png`, un mapa de calor de `retention_rate`
       con una fila por cohorte (eje vertical) y una columna por período
       (eje horizontal). Muestre los valores como porcentajes. Los períodos
       que todavía no se pueden observar para una cohorte no significan
       retención cero: déjelos vacíos en el mapa.

    La función también debe retornar la tabla de retención.

    Ejemplo del formato de `cohort_retention.csv`:

        cohort_month,period_index,active_customers,cohort_size,retention_rate
        2022-01,0,100,100,1.0
        2022-01,1,26,100,0.26
        ...
    """
    df = pd.read_csv("data/sales.csv.gz")
    df["OrderDate"] = pd.to_datetime(df["OrderDate"])

    df["order_month"] = df["OrderDate"].dt.to_period("M")
    df["cohort_period"] = df.groupby("CustomerID")["order_month"].transform("min")
    df["cohort_month"] = df["cohort_period"].astype(str)
    df["period_index"] = (
        (df["order_month"].dt.year - df["cohort_period"].dt.year) * 12
        + (df["order_month"].dt.month - df["cohort_period"].dt.month)
    )

    cohort_data = (
        df.groupby(["cohort_month", "period_index"], as_index=False)["CustomerID"]
        .nunique()
        .rename(columns={"CustomerID": "active_customers"})
    )

    cohort_sizes = (
        cohort_data[cohort_data["period_index"] == 0][
            ["cohort_month", "active_customers"]
        ]
        .rename(columns={"active_customers": "cohort_size"})
    )

    cohort_retention = pd.merge(cohort_data, cohort_sizes, on="cohort_month")
    cohort_retention["retention_rate"] = (
        cohort_retention["active_customers"] / cohort_retention["cohort_size"]
    )
    cohort_retention = cohort_retention.sort_values(
        ["cohort_month", "period_index"]
    ).reset_index(drop=True)

    os.makedirs("submission", exist_ok=True)
    cohort_retention.to_csv("submission/cohort_retention.csv", index=False)

    pivot = cohort_retention.pivot(
        index="cohort_month", columns="period_index", values="retention_rate"
    )

    fig, ax = plt.subplots(figsize=(12, 8))
    im = ax.imshow(pivot.values * 100, aspect="auto", cmap="Blues")

    ax.set_xticks(range(len(pivot.columns)))
    ax.set_xticklabels(pivot.columns)
    ax.set_yticks(range(len(pivot.index)))
    ax.set_yticklabels(pivot.index)
    ax.set_xlabel("Period Index")
    ax.set_ylabel("Cohort Month")
    ax.set_title("Cohort Retention (%)")

    for row in range(len(pivot.index)):
        for col in range(len(pivot.columns)):
            value = pivot.iloc[row, col]
            if pd.notna(value):
                ax.text(
                    col,
                    row,
                    f"{value * 100:.1f}%",
                    ha="center",
                    va="center",
                    fontsize=8,
                )

    fig.colorbar(im, ax=ax, label="Retention (%)")
    plt.tight_layout()
    plt.savefig("submission/cohort_retention_heatmap.png")
    plt.close(fig)

    return cohort_retention
