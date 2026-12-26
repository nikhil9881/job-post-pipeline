from pathlib import Path

POSTS = [
"""Associate Data Engineer
PixelForge Games, Pune

1-3 years. Salary 8-12 LPA.
Python, SQL, MongoDB, basic AWS.
You will help build player analytics pipelines.

Send resume to jobs@pixelforge-example.com with subject: ADE
""",
"""Principal Data Engineer - Remote (Singapore based, India candidates welcome)
Harbor Logistics

We are looking for a principal engineer with 10+ years of experience.
Compensation: SGD 9,000 - 12,000 per month.

Stack: Python, Go, Kafka, Flink, Snowflake, Terraform, Kubernetes.
You will set technical direction for the data platform.
""",
"""Data Engineer (Python / SQL)
ZenCart Commerce | Jaipur | Full time

Experience required: minimum 2 years
Salary range: 7 LPA to 10 LPA

JD:
Write SQL. Write Python. Fix broken pipelines at 2 AM sometimes. Be nice to analysts.

Skills: SQL, Python, Airflow, Postgres, Metabase
""",
"""DATA ENGINEER - GCP

Company name confidential (top consulting firm)
Location: Pune / Bengaluru / Hyderabad
Experience: 5-9 years
Salary: best in industry

BigQuery | Dataflow | Python | SQL | Terraform | dbt | Cloud Composer

Only candidates who can join within 15 days.
""",
"""Senior Data Engineer, Real-Time Systems
FlashPay, Bengaluru (hybrid, 3 days in office)

About 6 to 9 years of experience
35 - 50 LPA + ESOPs

You will build low-latency pipelines for payments data using Kafka, Flink, Redis, ClickHouse and Python. Strong understanding of exactly-once semantics is a must.

We value ownership and a bias for action.
""",
"""Data Engineering Intern
EduSpark, Remote

Stipend: Rs 15,000 per month
Duration: 6 months
No experience needed, but you should know basic Python and SQL.
Bonus: any project with Pandas, Postgres or Docker.

Pre-placement offer possible based on performance.
""",
"""Data Architect
MedCore Health Systems
Mumbai (on-site)

12-16 years
CTC 45-60 LPA

Define enterprise data models, governance and security for patient data. Hands-on with Azure Synapse, Databricks, Purview, SQL, Python. Knowledge of healthcare data standards is a plus.
""",
"""Backend + Data Engineer
TinyTools SaaS (seed stage), Remote

We are 8 people. We need one person who can build APIs in FastAPI and also own our data pipelines. 3+ years. Python, Postgres, Redis, Docker, some AWS. Pay: 14-20 LPA, negotiable for strong candidates.

Interview process: 2 calls and one small take-home.
""",
"""Data Engineer - Contract to Hire
RetailX Consulting, Ahmedabad

3-6 yrs | Rs 1,20,000 - 1,60,000 per month for first 6 months

Required: PySpark, Hive, SQL, Azure Data Factory, ADLS
Optional: Power BI, Delta Lake

Location: Ahmedabad. Relocation support not available.
""",
"""We're hiring a Data Platform Engineer!

Company: Lumen Cloud (Dubai, UAE)
Experience: 4-8 years
Salary: AED 18,000 - 26,000 monthly, tax free

What we use: Python, Spark, Airflow, S3, Trino, Iceberg, Kubernetes, Grafana.

Visa and flight tickets provided. Apply through our careers page.
""",
]

raw = Path("raw")
raw.mkdir(exist_ok=True)

for i, text in enumerate(POSTS, start=11):
    (raw / f"job_{i:02d}.txt").write_text(text, encoding="utf-8")

print(f"Wrote {len(POSTS)} more files to {raw.resolve()}")