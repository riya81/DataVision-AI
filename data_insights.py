
import os
import json
from dotenv import load_dotenv
from groq import Groq
from data_profiler import profile_dataset

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("Groq API key not found.")

client = Groq(api_key=api_key)


def generate_data_description(profile):

    # Send only column names, data types and one sample row
    profile_summary = {
        "file_name": profile["file_name"],
        "total_rows": profile["total_rows"],
        "total_columns": profile["total_columns"],
        "columns": [
            {
                "name": col["name"],
                "type": col["data_type"]
            }
            for col in profile["columns"]
        ],
        "sample_record": (
            profile["sample_records"][0]
            if profile["sample_records"] else {}
        )
    }

    prompt = f"""
You are a professional data analyst.

Based on the dataset information below, write a short
description under the heading "About the Data".

Explain:
1. What the dataset contains.
2. What information is available.
3. What useful analysis can be performed.

Write 80-100 words in simple, professional language.
Do not invent facts.

DATASET INFORMATION:
{json.dumps(profile_summary, default=str)}
"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": "You are an expert data analyst. Give concise and informative answers."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        max_completion_tokens=800,
        include_reasoning=False
    )

    description = response.choices[0].message.content

    if not description or not description.strip():
        raise ValueError(
            "The AI returned an empty description. Please try again."
        )

    return description.strip()


if __name__ == "__main__":

    profile = profile_dataset("data/FIFA 2021.csv")

    description = generate_data_description(profile)

    print("\nABOUT THE DATA")
    print("-------------------------")
    print(description)
