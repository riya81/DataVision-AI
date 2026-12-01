
import os
import json
import re
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("Groq API key not found.")

client = Groq(api_key=api_key)


# --------------------------------------------------
# 1. Generate dashboard recommendations dynamically
# --------------------------------------------------

def generate_dashboard_config(profile):

    columns = profile["columns"]

    dataset_info = {
        "total_rows": profile["total_rows"],
        "total_columns": profile["total_columns"],
        "columns": columns,
        "sample_records": profile["sample_records"][:2]
    }

    prompt = f"""
You are an expert data analyst.

Study the supplied dataset information and recommend
a useful analytical dashboard.

The dataset can belong to ANY business domain.

Identify suitable KPIs and charts based only on the
available columns and sample records.

Return ONLY valid JSON using this structure:

{{
    "kpis": [
        {{
            "title": "Descriptive KPI name",
            "column": "existing column name",
            "aggregation": "count"
        }}
    ],
    "charts": [
        {{
            "title": "Descriptive chart title",
            "chart_type": "bar",
            "x_column": "existing categorical column",
            "y_column": "existing numerical column",
            "aggregation": "mean"
        }}
    ]
}}

RULES:

1. Recommend 3 to 4 meaningful KPIs.
2. Recommend 3 to 5 meaningful charts.
3. Use only columns provided in the dataset.
4. Never assume the dataset belongs to a particular domain.
5. Do not invent metrics or column names.
6. KPI aggregations: count, nunique, sum, mean, min, max.
7. Chart types: bar, line, pie, histogram.
8. Use sum, mean, min or max only for numerical columns.
9. Use count or nunique for categorical columns.
10. For histogram, use a numerical x_column and set
    y_column to null and aggregation to null.
11. For pie charts, use a categorical x_column and
    aggregation count or nunique.
12. For other charts, use a suitable x_column and
    y_column, with a valid aggregation.
13. Avoid recommending duplicate or meaningless charts.
14. If a useful KPI or chart cannot be created,
    recommend fewer rather than inventing one.

DATASET INFORMATION:

{json.dumps(dataset_info, default=str)}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a dataset-independent analytics "
                    "dashboard recommendation engine. "
                    "Return valid JSON only."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        max_completion_tokens=1400,
        include_reasoning=False
    )

    content = response.choices[0].message.content

    if not content:
        raise ValueError("The AI returned an empty dashboard configuration.")

    # Extract JSON even if the model adds Markdown fences
    content = content.strip()
    content = re.sub(r"^```(?:json)?\s*", "", content, flags=re.I)
    content = re.sub(r"\s*```$", "", content)

    try:
        config = json.loads(content)
    except json.JSONDecodeError as e:
        raise ValueError(f"Invalid dashboard JSON: {e}")

    return validate_dashboard_config(config, columns)


# --------------------------------------------------
# 2. Validate the LLM recommendations
# --------------------------------------------------

def validate_dashboard_config(config, columns):

    available_columns = {
        col["name"]: col["data_type"].lower()
        for col in columns
    }

    numeric_types = (
        "int", "float", "double", "decimal"
    )

    def is_numeric(column):
        return any(
            dtype in available_columns[column]
            for dtype in numeric_types
        )

    valid_aggregations = {
        "count", "nunique", "sum", "mean", "min", "max"
    }

    valid_chart_types = {
        "bar", "line", "pie", "histogram"
    }

    validated = {
        "kpis": [],
        "charts": []
    }

    # Validate KPIs
    for kpi in config.get("kpis", []):

        column = kpi.get("column")
        aggregation = kpi.get("aggregation")

        if column not in available_columns:
            continue

        if aggregation not in valid_aggregations:
            continue

        if aggregation in {"sum", "mean", "min", "max"}:
            if not is_numeric(column):
                continue

        validated["kpis"].append(kpi)

    # Validate charts
    for chart in config.get("charts", []):

        chart_type = chart.get("chart_type")
        x_column = chart.get("x_column")
        y_column = chart.get("y_column")
        aggregation = chart.get("aggregation")

        if chart_type not in valid_chart_types:
            continue

        if x_column not in available_columns:
            continue

        if chart_type == "histogram":
            if not is_numeric(x_column):
                continue

            if y_column is not None or aggregation is not None:
                continue

        elif chart_type == "pie":
            if is_numeric(x_column):
                continue

            if aggregation not in {"count", "nunique"}:
                continue

            if y_column is not None:
                continue

        else:
            if y_column not in available_columns:
                continue

            if not is_numeric(y_column):
                continue

            if aggregation not in {"sum", "mean", "min", "max"}:
                continue

        validated["charts"].append(chart)

    if not validated["kpis"] and not validated["charts"]:
        raise ValueError(
            "The AI could not recommend valid dashboard components."
        )

    return validated


# --------------------------------------------------
# 3. Test the dashboard generator
# --------------------------------------------------

if __name__ == "__main__":

    from data_profiler import profile_dataset

    profile = profile_dataset("data/FIFA 2021.csv")

    dashboard = generate_dashboard_config(profile)

    print("\nGENERATED DASHBOARD CONFIGURATION")
    print("---------------------------------")

    print(json.dumps(dashboard, indent=4))
