from sql_generator import generate_sql
from database_connection import execute_query


def ask_database(question, db_path="data/sales.db"):

    print("\nGenerating SQL...")

    sql_query = generate_sql(question, db_path)
    if sql_query.strip().upper() == "UNANSWERABLE":
        return None, None

    print("\nGenerated SQL:")
    print(sql_query)

    print("\nValidating and executing query...")

    result = execute_query(sql_query, db_path)

    return sql_query, result


if __name__ == "__main__":

    question = "Which product generated the highest revenue?"

    sql, result = ask_database(question)

    print("\nFinal Results:")
    print(result)