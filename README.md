# Job Post Pipeline

An ETL pipeline that turns messy job postings into clean, structured rows in Postgres, using an LLM as the transform step, with semantic search and evaluation on top.

Messy text files go in. Validated, normalised data comes out. Reruns never create duplicates. You can then search the jobs by meaning, and the search quality is measured, not guessed.

## What it does

1. Reads every `.txt` job post from the `raw/` folder.
2. Sends each one to Gemini with a strict prompt and a Pydantic schema, and gets back JSON.
3. Validates the JSON with Pydantic. Retries up to 3 times with exponential backoff if a call fails.
4. Normalises salaries into plain numbers with a currency and a period (for example, 25 LPA becomes 2,500,000 INR per year), and classifies employment type (full_time, contract, contract_to_hire, internship, part_time).
5. Upserts into a Postgres table (Neon), keyed on a hash of the file content, so running it twice does not duplicate rows.
6. Logs input and output tokens for every call to `cost_log.csv`.
7. Embeds each job (title, company, location, work mode, employment type, skills, pay) with Gemini's embedding model and stores the vector in the same table using pgvector.
8. Lets you search jobs by meaning with `search.py`, and scores that search against a hand-labelled test set with `eval.py`.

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
    employment_type:      full_time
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
- **Search quality is measured, not assumed.** A hand-labelled evaluation set and a scoring script catch regressions before they reach anyone relying on the search.

## Stack

Python, Gemini API (google-genai) for extraction and embeddings, Pydantic, Tenacity, PostgreSQL (Neon) with pgvector, psycopg 3.

## Setup

    python -m venv venv
    venv\Scripts\activate
    python -m pip install pydantic tenacity "psycopg[binary]" python-dotenv google-genai

Create a `.env` file (never commit it):

    DATABASE_URL=your_postgres_connection_string
    GEMINI_API_KEY=your_key
    GEMINI_MODEL=gemini-3.5-flash-lite
    EMBED_MODEL=gemini-embedding-2

Put your job post text files in `raw/`, then run:

    python pipeline.py

Run it twice to check idempotency: the row count should not change.

Then build the search index and try it:

    python embed.py
    python search.py real-time streaming with Kafka

And check search quality:

    python eval.py

## Sample data

The 20 posts in `raw/` are synthetic, written to be messy on purpose: different layouts, salary formats (LPA, lakh per month, AED, SGD), hidden company names, and junk like walk-in notices.

## Semantic search (pgvector)

Each job is turned into a short text (title, company, location, work mode, employment type, skills, pay) and embedded with Gemini (`gemini-embedding-2`, 768 dimensions). Vectors are stored in the same Postgres table in a `vector(768)` column using the pgvector extension, so there is no separate vector database to run.

- `embed.py` embeds every row that has no embedding yet, so it is safe to rerun.
- `search.py` embeds a question and returns the closest jobs by cosine distance.

Example:

    python search.py real-time streaming with Kafka

## Evaluation

To measure search quality instead of judging it by feel, there is a hand-labelled test set (`eval_set.json`) of 15 questions, each with the job files that are correct answers. `eval.py` runs every question through `search.py` and reports:

- **Hit rate @ 5**: the share of questions where at least one correct job is in the top 5 results.
- **Mean reciprocal rank (MRR)**: how high the first correct result ranks. 1.0 means always first.

### Results

| Version | Hit rate @ 5 | MRR |
| --- | --- | --- |
| Baseline (title, company, location, work mode, skills) | 14/15 (93%) | 0.93 |
| Plus pay and pay period in the embedded text | 14/15 (93%) | 0.93 |
| Plus employment type (new extracted field) | 15/15 (100%) | 0.933 |

### What the evaluation found

The one failing question was "contract role paid per month". Adding pay to the embedded text did not fix it. The cause was a data gap, not a weak search: the schema had no employment type, so nothing in the data said which jobs were contract roles.

The fix was upstream. I added an `employment_type` field to the extraction schema and prompt, backfilled it with an idempotent re-run of the pipeline, and added it to the embedded text. The extraction also needed a prompt rule after the first run labelled an internship as contract-to-hire because the post mentioned a possible job offer.

### Limits

The test set is small (15 questions) and the sample posts are synthetic, written by me, so a perfect score here shows the method works, not that quality would hold on real postings. Next steps are a larger set built from real posts and a per-field accuracy check on the extraction itself.

## What I would add next

- A larger evaluation set built from real job postings, with a per-field accuracy score on extraction, not just search.
- A data quality check that flags suspicious values, such as a minimum salary above the maximum.
- Scheduling with Airflow or cron, and a dashboard on top of the table.