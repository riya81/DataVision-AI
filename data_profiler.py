
import os
import pandas as pd


def profile_dataset(file_path):

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".csv":
        df = pd.read_csv(file_path)

    elif extension in [".xlsx", ".xls"]:
        df = pd.read_excel(file_path)

    else:
        raise ValueError("Only CSV and Excel files are supported.")

    if df.empty:
        raise ValueError("The uploaded dataset is empty.")

    profile = {
        "file_name": os.path.basename(file_path),
        "total_rows": len(df),
        "total_columns": len(df.columns),

        "columns": [
            {
                "name": str(column),
                "data_type": str(df[column].dtype)
            }
            for column in df.columns
        ],

        "sample_records": (
            df.head(5)
            .fillna("")
            .astype(str)
            .to_dict(orient="records")
        )
    }

    return profile


if __name__ == "__main__":

    result = profile_dataset("data/FIFA 2021.csv")

    print("DATASET PROFILE")
    print("----------------------")
    print("File:", result["file_name"])
    print("Rows:", result["total_rows"])
    print("Columns:", result["total_columns"])

    print("\nColumn Information:")
    for column in result["columns"]:
        print(column)

    print("\nSample Records:")
    print(result["sample_records"])
