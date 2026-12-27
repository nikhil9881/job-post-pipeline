import sys

import psycopg
from dotenv import dotenv_values
from google import genai
from google.genai import types

env = dotenv_values(".env")
client = genai.Client(api_key=env["GEMINI_API_KEY"])
EMBED_MODEL = env["EMBED_MODEL"]
DB_URL = env["DATABASE_URL"]
DIMS = 768


def search(question, k=5):
    result = client.models.embed_content(
        model=EMBED_MODEL,
        contents=question,
        config=types.EmbedContentConfig(output_dimensionality=DIMS),
    )
    vec = result.embeddings[0].values
    vec_text = "[" + ",".join(str(x) for x in vec) + "]"

    with psycopg.connect(DB_URL) as conn:
        return conn.execute(
            "SELECT source_file, job_title, company, location, "
            "1 - (embedding <=> %s::vector) AS similarity "
            "FROM jobs WHERE embedding IS NOT NULL "
            "ORDER BY embedding <=> %s::vector LIMIT %s",
            (vec_text, vec_text, k),
        ).fetchall()


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "real-time streaming with Kafka"
    print(f"Question: {question}\n")
    for source_file, title, company, location, sim in search(question):
        print(f"{sim:.3f}  {source_file}  {title} | {company} | {location}")