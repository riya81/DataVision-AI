
import pandas as pd
import plotly.express as px


def calculate_kpis(df, config):

    results = []

    for kpi in config["kpis"]:

        column = kpi["column"]
        aggregation = kpi["aggregation"]

        if aggregation == "count":
            value = df[column].count()

        elif aggregation == "nunique":
            value = df[column].nunique()

        elif aggregation == "sum":
            value = df[column].sum()

        elif aggregation == "mean":
            value = df[column].mean()

        elif aggregation == "min":
            value = df[column].min()

        elif aggregation == "max":
            value = df[column].max()

        else:
            continue

        results.append({
            "title": kpi["title"],
            "value": value
        })

    return results


def generate_charts(df, config):

    charts = []

    for chart in config["charts"]:

        chart_type = chart["chart_type"]
        x = chart["x_column"]
        y = chart.get("y_column")
        aggregation = chart.get("aggregation")

        if chart_type == "bar":

            grouped = (
                df.groupby(x, dropna=False)[y]
                .agg(aggregation)
                .reset_index()
                .sort_values(y, ascending=False)
                .head(15)
            )

            fig = px.bar(
                grouped,
                x=x,
                y=y,
                title=chart["title"]
            )

        elif chart_type == "line":

            grouped = (
                df.groupby(x, dropna=False)[y]
                .agg(aggregation)
                .reset_index()
            )

            fig = px.line(
                grouped,
                x=x,
                y=y,
                title=chart["title"]
            )

        elif chart_type == "pie":

            grouped = (
                df[x]
                .value_counts()
                .head(10)
                .reset_index()
            )

            grouped.columns = [x, "count"]

            fig = px.pie(
                grouped,
                names=x,
                values="count",
                title=chart["title"]
            )

        elif chart_type == "histogram":

            fig = px.histogram(
                df,
                x=x,
                title=chart["title"]
            )

        else:
            continue

        charts.append(fig)

    return charts


if __name__ == "__main__":

    from data_profiler import profile_dataset
    from dashboard_generator import generate_dashboard_config

    file_path = "data/FIFA 2021.csv"

    df = pd.read_csv(file_path)

    profile = profile_dataset(file_path)

    config = generate_dashboard_config(profile)

    kpis = calculate_kpis(df, config)

    print("\nCALCULATED KPIs")
    print("-------------------------")

    for kpi in kpis:
        print(kpi["title"], ":", kpi["value"])

    charts = generate_charts(df, config)

    print("\nCharts generated:", len(charts))

    for chart in charts:
        print(chart.layout.title.text)

    if charts:
        charts[0].show()
