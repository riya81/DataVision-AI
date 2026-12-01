
import os
import re
import sqlite3
import pandas as pd


def clean_table_name(name):
    """Convert a worksheet or filename into a valid SQLite table name."""

    name = os.path.splitext(name)[0]
    name = re.sub(r"\W+", "_", name.strip().lower())
    name = name.strip("_")

    if not name:
        name = "uploaded_data"

    if name[0].isdigit():
        name = f"table_{name}"

    return name


def load_dataset(file_path, db_path="data/uploaded_data.db"):
    """Load a CSV or Excel file into a SQLite database."""

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".csv":
        data = pd.read_csv(file_path)

        if data.empty:
            raise ValueError("The uploaded CSV file is empty.")

        table_name = clean_table_name(os.path.basename(file_path))

        with sqlite3.connect(db_path) as connection:
            data.to_sql(
                table_name,
                connection,
                if_exists="replace",
                index=False
            )

        return [table_name]

    elif extension in [".xlsx", ".xls"]:
        sheets = pd.read_excel(
            file_path,
            sheet_name=None
        )

        if not sheets:
            raise ValueError("No worksheets found in the Excel file.")

        loaded_tables = []

        with sqlite3.connect(db_path) as connection:
            for sheet_name, data in sheets.items():

                if data.empty:
                    continue

                table_name = clean_table_name(sheet_name)

                data.to_sql(
                    table_name,
                    connection,
                    if_exists="replace",
                    index=False
                )

                loaded_tables.append(table_name)

        if not loaded_tables:
            raise ValueError("The Excel file contains no data.")

        return loaded_tables

    else:
        raise ValueError(
            "Unsupported file format. Please upload CSV or Excel."
        )
