import time

import psycopg
from dotenv import dotenv_values
from google import genai
from google.genai import types
from tenacity import retry, stop_after_attempt, wait_exponential

env = dotenv_values(".env")
client = genai.Client(api_key=env["GEMINI_API_KEY"])
EMBED_MODEL = env["EMBED_MODEL"]
DB_URL = env["DATABASE_URL"]
DIMS = 768


def job_to_text(r):
    """Turn one job row into a short text that captures its meaning."""
    parts = [
        f"Job title: {r['job_title']}",
        f"Company: {r['company'] or 'unknown'}",
        f"Location: {r['location'] or 'unknown'}",
        f"Work mode: {r['work_mode'] or 'unknown'}",
        f"Employment type:{r.get('employment_type') or 'unknown'}",
        f"Skills: {', '.join(r['skills'] or [])}",
    ]
    if r.get("salary_min") is not None:
        parts.append(
            f"Pay: {r['salary_min']:.0f} to {r['salary_max'] or r['salary_min']:.0f} "
            f"{r.get('salary_currency') or ''} per {r.get('salary_period') or 'unknown period'}"
        )
    else:
        parts.append("Pay: not stated")
    return "\n".join(parts)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=2, min=2, max=30), reraise=True)
def embed(text):
    result = client.models.embed_content(
        model=EMBED_MODEL,
        contents=text,
        config=types.EmbedContentConfig(output_dimensionality=DIMS),
    )
    return result.embeddings[0].values


def main():
    with psycopg.connect(DB_URL) as conn:
        rows = conn.execute(
            "SELECT content_hash, job_title, company, location, work_mode, skills, "
            "salary_min, salary_max, salary_currency, salary_period, employment_type "
            "FROM jobs WHERE embedding IS NULL"
        ).fetchall()
        print(f"{len(rows)} jobs need embeddings")

        for (content_hash, title, company, location, work_mode, skills,
             smin, smax, scur, sper,etype) in rows:
            row = {
                "job_title": title, "company": company, "location": location,
                "work_mode": work_mode, "skills": skills,
                "salary_min": smin, "salary_max": smax,
                "salary_currency": scur, "salary_period": sper, 
		"employment_type":etype,
            }
            vec = embed(job_to_text(row))
            vec_text = "[" + ",".join(str(x) for x in vec) + "]"
            conn.execute(
                "UPDATE jobs SET embedding = %s::vector WHERE content_hash = %s",
                (vec_text, content_hash),
            )
            conn.commit()
            print(f"embedded: {title} | {company}")
            time.sleep(0.7)

        done = conn.execute("SELECT count(*) FROM jobs WHERE embedding IS NOT NULL").fetchone()[0]
        print(f"Jobs with embeddings: {done}")


if __name__ == "__main__":
    main()