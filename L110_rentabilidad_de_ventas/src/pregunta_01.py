import os
import pandas as pd


DISCOUNT_BANDS = ["0%", "1%-5%", "6%-10%", "más de 10%"]


def get_discount_band(discount):
    if discount == 0:
        return "0%"
    if discount <= 0.05:
        return "1%-5%"
    if discount <= 0.10:
        return "6%-10%"
    return "más de 10%"


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una cadena de suministros de oficina vende mucho, pero la gerencia
    sospecha que parte de esas ventas no deja utilidad. El archivo
    `data/superstore_orders.csv.gz` tiene una fila por línea de pedido, con
    el número de pedido (`Order ID`), las ventas (`Sales`), la utilidad
    (`Profit`), el descuento aplicado (`Discount`, como proporción), el
    segmento del cliente (`Customer Segment`) y la categoría del producto
    (`Product Category`). Una utilidad negativa significa que la línea se
    vendió con pérdida.

    Use estas definiciones:

    - Margen (`profit_margin`): utilidad sobre ventas.
    - Línea con pérdida: una línea cuya utilidad es negativa.
    - `loss_line_rate`: la proporción de líneas con pérdida.
    - `lost_profit`: la suma de las pérdidas de las líneas con pérdida,
      escrita como número positivo.
    - Rango de descuento (`discount_band`): `0%` si no hubo descuento,
      `1%-5%` si fue mayor que 0 y hasta 5 %, `6%-10%` si fue mayor que 5 % y
      hasta 10 %, y `más de 10%` en otro caso.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `profitability_summary.csv`, con una sola fila: `lines` (cantidad de
       líneas), `orders` (pedidos distintos), `sales`, `profit`,
       `profit_margin`, `loss_lines` (cantidad de líneas con pérdida),
       `loss_line_rate` y `lost_profit`.

    2. `discount_summary.csv`, con una fila por rango de descuento, en el
       orden en que se definieron arriba: `discount_band`, `lines`, `sales`,
       `profit`, `profit_margin`, `loss_line_rate` y `lost_profit`.

    3. `priority_segments.csv`, con los cinco segmentos segmento–categoría
       que más utilidad pierden: `Customer Segment`, `Product Category`,
       `lines`, `sales`, `profit`, `profit_margin` y `lost_profit`. Considere
       solamente segmentos con al menos 100 líneas y ordénelos por
       `lost_profit` de mayor a menor.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `discount_summary.csv`:

        discount_band,lines,sales,profit,profit_margin,loss_line_rate,...
        0%,166,170539.05,29472.3789,0.1728,0.488,...
        ...
    """
    df = pd.read_csv("data/superstore_orders.csv.gz", sep=";", decimal=",")
    lines = len(df)
    orders = df["Order ID"].nunique()
    sales = df["Sales"].sum()
    profit = df["Profit"].sum()
    loss_df = df[df["Profit"] < 0]
    loss_lines = len(loss_df)
    lost_profit = -loss_df["Profit"].sum()

    profitability_summary = pd.DataFrame(
        [
            {
                "lines": lines,
                "orders": orders,
                "sales": sales,
                "profit": profit,
                "profit_margin": profit / sales,
                "loss_lines": loss_lines,
                "loss_line_rate": loss_lines / lines,
                "lost_profit": lost_profit,
            }
        ]
    )

    df["discount_band"] = df["Discount"].apply(get_discount_band)
    discount_rows = []
    for band in DISCOUNT_BANDS:
        group = df[df["discount_band"] == band]
        band_lines = len(group)
        band_sales = group["Sales"].sum()
        band_profit = group["Profit"].sum()
        band_loss = group[group["Profit"] < 0]
        discount_rows.append(
            {
                "discount_band": band,
                "lines": band_lines,
                "sales": band_sales,
                "profit": band_profit,
                "profit_margin": band_profit / band_sales,
                "loss_line_rate": len(band_loss) / band_lines,
                "lost_profit": -band_loss["Profit"].sum(),
            }
        )
    discount_summary = pd.DataFrame(discount_rows)

    segment_rows = []
    for (segment, category), group in df.groupby(
        ["Customer Segment", "Product Category"]
    ):
        if len(group) < 100:
            continue
        seg_sales = group["Sales"].sum()
        seg_profit = group["Profit"].sum()
        seg_loss = group[group["Profit"] < 0]
        segment_rows.append(
            {
                "Customer Segment": segment,
                "Product Category": category,
                "lines": len(group),
                "sales": seg_sales,
                "profit": seg_profit,
                "profit_margin": seg_profit / seg_sales,
                "lost_profit": -seg_loss["Profit"].sum(),
            }
        )

    priority_segments = (
        pd.DataFrame(segment_rows)
        .sort_values("lost_profit", ascending=False)
        .head(5)
        .reset_index(drop=True)
    )

    os.makedirs("submission", exist_ok=True)
    profitability_summary.to_csv("submission/profitability_summary.csv", index=False)
    discount_summary.to_csv("submission/discount_summary.csv", index=False)
    priority_segments.to_csv("submission/priority_segments.csv", index=False)

    return profitability_summary, discount_summary, priority_segments
