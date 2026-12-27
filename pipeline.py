import os
import hashlib
import time
from pathlib import Path
from typing import Optional, List

import psycopg
from dotenv import dotenv_values
from pydantic import BaseModel, ValidationError
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from google import genai
from google.genai import types

env = dotenv_values(".env")
client = genai.Client(api_key=env["GEMINI_API_KEY"])
MODEL = env["GEMINI_MODEL"]
DATABASE_URL = env["DATABASE_URL"]

# Gemini pricing for flash-lite is tiny; using a placeholder rate per 1M tokens.
# Update these if you check the current price on ai.google.dev/pricing.
PRICE_IN_PER_M = 0.0  # free tier
PRICE_OUT_PER_M = 0.0  # free tier


class Job(BaseModel):
    job_title: str
    company: Optional[str] = None
    location: Optional[str] = None
    work_mode: Optional[str] = None
    experience_min_years: Optional[float] = None
    experience_max_years: Optional[float] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    salary_currency: Optional[str] = None
    salary_period: Optional[str] = None
    employment_type: Optional[str] = None
    skills: List[str] = []


PROMPT = """Extract fields from this job post.
Rules:
- Return null for anything not stated. Never guess.
- Convert salary to plain numbers. 1 LPA = 100000 INR per year. 1 lakh = 100000.
- work_mode must be one of: remote, hybrid, onsite, or null.
- employment_type must be one of: full_time, contract, contract_to_hire, internship, part_time, or null if not stated. A post that says contract with a              possible permanent offer is contract_to_hire. An internship with a stipend is internship.
- if the post says internship, intern, or stipend, employment_type is internship, even if a pre-placment offer or job offer is possible later. only use
contract_to_hire when the post says contract first and permanent later
- skills is a list of short tool or technology names.

Job post:
"""


class ExtractionError(Exception):
    pass


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=2, min=2, max=20),
    retry=retry_if_exception_type(ExtractionError),
)
def extract(text: str) -> tuple[Job, int, int]:
    try:
        response = client.models.generate_content(
            model=MODEL,
            contents=PROMPT + text,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=Job,
            ),
        )
        job = Job.model_validate_json(response.text)
        u = response.usage_metadata
        return job, u.prompt_token_count, u.candidates_token_count
    except (ValidationError, Exception) as e:
        # Any failure here gets retried by tenacity, up to 3 tries total.
        raise ExtractionError(str(e))


def file_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def ensure_tables(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            content_hash TEXT PRIMARY KEY,
            source_file TEXT,
            job_title TEXT,
            company TEXT,
            location TEXT,
            work_mode TEXT,
            experience_min_years REAL,
            experience_max_years REAL,
            salary_min REAL,
            salary_max REAL,
            salary_currency TEXT,
            salary_period TEXT,
            employment_type Text,
            skills TEXT[]
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS run_log (
            id SERIAL PRIMARY KEY,
            source_file TEXT,
            status TEXT,
            input_tokens INT,
            output_tokens INT,
            cost_usd REAL,
            error TEXT,
            created_at TIMESTAMP DEFAULT now()
        )
    """)
    conn.commit()


def upsert_job(conn, h: str, source_file: str, job: Job):
    conn.execute("""
        INSERT INTO jobs (content_hash, source_file, job_title, company, location,
            work_mode, experience_min_years, experience_max_years,
            salary_min, salary_max, salary_currency, salary_period,employment_type, skills)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT (content_hash) DO UPDATE SET
            job_title = EXCLUDED.job_title,
            company = EXCLUDED.company,
            location = EXCLUDED.location,
            work_mode = EXCLUDED.work_mode,
            experience_min_years = EXCLUDED.experience_min_years,
            experience_max_years = EXCLUDED.experience_max_years,
            salary_min = EXCLUDED.salary_min,
            salary_max = EXCLUDED.salary_max,
            salary_currency = EXCLUDED.salary_currency,
            salary_period = EXCLUDED.salary_period,
            employment_type = EXCLUDED.employment_type,
            skills = EXCLUDED.skills
    """, (h, source_file, job.job_title, job.company, job.location, job.work_mode,
          job.experience_min_years, job.experience_max_years,
          job.salary_min, job.salary_max, job.salary_currency, job.salary_period,job.employment_type,
          job.skills))


def log_run(conn, source_file, status, in_tok=0, out_tok=0, cost=0.0, error=None):
    conn.execute("""
        INSERT INTO run_log (source_file, status, input_tokens, output_tokens, cost_usd, error)
        VALUES (%s,%s,%s,%s,%s,%s)
    """, (source_file, status, in_tok, out_tok, cost, error))


def main():
    conn = psycopg.connect(DATABASE_URL, autocommit=False)
    ensure_tables(conn)

    raw_dir = Path("raw")
    files = sorted(raw_dir.glob("*.txt"))

    ok, failed = 0, 0
    total_in, total_out, total_cost = 0, 0, 0.0

    for f in files:
        text = f.read_text(encoding="utf-8")
        h = file_hash(text)
        try:
            job, in_tok, out_tok = extract(text)
            cost = (in_tok / 1_000_000) * PRICE_IN_PER_M + (out_tok / 1_000_000) * PRICE_OUT_PER_M
            upsert_job(conn, h, f.name, job)
            log_run(conn, f.name, "ok", in_tok, out_tok, cost)
            conn.commit()
            ok += 1
            total_in += in_tok
            total_out += out_tok
            total_cost += cost
            print(f"[ok] {f.name}: {job.job_title}")
        except Exception as e:
            conn.rollback()
            log_run(conn, f.name, "failed", error=str(e))
            conn.commit()
            failed += 1
            print(f"[FAILED] {f.name}: {e}")
        time.sleep(1)  # be gentle with the free tier rate limit

    print("\n--- Summary ---")
    print(f"Processed: {ok} ok, {failed} failed")
    print(f"Tokens: {total_in} in, {total_out} out")
    print(f"Estimated cost: ${total_cost:.4f}")
    conn.close()


if __name__ == "__main__":
    main()