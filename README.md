# Job-post-pipeline


An ETL pipeline that turns messy job postings into clean, structured rows in Postgres, using an LLM as the transform step.

Messy text files go in. Validated, normalised data comes out. Reruns never create duplicates.

## What it does

1. Reads every `.txt` job post from the `raw/` folder.
2. Sends each one to Gemini with a strict prompt and a Pydantic schema, and gets back JSON.
3. Validates the JSON with Pydantic. Retries up to 3 times with exponential backoff if a call fails.
4. Normalises salaries into plain numbers with a currency and a period (for example, 25 LPA becomes 2,500,000 INR per year).
5. Upserts into a Postgres table (Neon), keyed on a hash of the file content, so running it twice does not duplicate rows.
6. Logs input and output tokens for every call to `cost_log.csv`.
7. Prints a summary: files processed, succeeded, failed, and total rows in the table.

## Example

Input (`raw/job_01.txt`):

    Senior Data Engineer - Pune (Hybrid)
    Acme Analytics Pvt Ltd

    We are hiring! 5-8 years experience.
    Salary: 25-35 LPA

    Must have: Python, SQL, Airflow, Spark, AWS (S3, Glue)
    Good to have: Kafka, dbt
    ...
    Apply now!!! Share your CV at hr@acme-example.com

Output (row in the `jobs` table):

    job_title:            Senior Data Engineer
    company:              Acme Analytics Pvt Ltd
    location:             Pune
    work_mode:            hybrid
    experience_min_years: 5
    experience_max_years: 8
    salary_min:           2500000
    salary_max:           3500000
    salary_currency:      INR
    salary_period:        year
    skills:               Python, SQL, Airflow, Spark, AWS, Kafka, dbt

## Design choices

- **Nulls over guesses.** If a post says "best in industry" or hides the company, the field stays empty. The prompt forbids inventing values.
- **Schema enforced.** Pydantic rejects malformed model output, and the retry wrapper tries again.
- **Idempotent loads.** A SHA-256 hash of the file content is the primary key, and the insert is an upsert.
- **Cost visibility.** Every call logs tokens, so cost per run is measurable.
- **Failure isolation.** One bad file is logged and skipped. The rest of the run continues.

## Stack

Python, Gemini API (google-genai), Pydantic, Tenacity, PostgreSQL (Neon), psycopg 3.

## Setup

    python -m venv venv
    venv\Scripts\activate
    python -m pip install pydantic tenacity "psycopg[binary]" python-dotenv google-genai

Create a `.env` file (never commit it):

    DATABASE_URL=your_postgres_connection_string
    GEMINI_API_KEY=your_key
    GEMINI_MODEL=gemini-3.5-flash-lite

Put your job post text files in `raw/`, then run:

    python pipeline.py

Run it twice to check idempotency: the row count should not change.

## Sample data

The 20 posts in `raw/` are synthetic, written to be messy on purpose: different layouts, salary formats (LPA, lakh per month, AED, SGD), hidden company names, and junk like walk-in notices.

## What I would add next

- An evaluation set with hand-labelled answers and an accuracy score per field.
- A data quality check that flags suspicious values, such as a minimum salary above the maximum.
- Scheduling with Airflow or cron, and a dashboard on top of the table.
