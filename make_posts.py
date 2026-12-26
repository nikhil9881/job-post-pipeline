from pathlib import Path

POSTS = [
"""Senior Data Engineer - Pune (Hybrid)
Acme Analytics Pvt Ltd

We are hiring! 5-8 years experience.
Salary: 25-35 LPA

Must have: Python, SQL, Airflow, Spark, AWS (S3, Glue)
Good to have: Kafka, dbt

Responsibilities
- Build and maintain batch and streaming pipelines
- Own data quality and monitoring

Apply now!!! Share your CV at hr@acme-example.com
""",
"""Job Title: Data Engineer II
Company: Brightwave Technologies
Location: Bengaluru, India

About the role: Brightwave is looking for a data engineer with around 3 years of experience to join our platform team. You will work with Python, PostgreSQL, Kafka and Docker. Experience with Snowflake is a plus. We offer competitive pay and flexible hours.
""",
""" URGENT OPENING 
Junior Data Engineer
Northstar Retail Systems | Remote (India)
0-2 yrs | Rs 6,00,000 - 9,00,000 per annum

Skills: SQL, Python, Excel, basic ETL, Power BI

Freshers with good SQL can apply. Immediate joiners preferred.
""",
"""Lead Data Engineer
Orbit Fintech, Mumbai

Experience: 8+ years
CTC: Not disclosed

What you'll do:
  * Design lakehouse architecture on Databricks
  * Mentor a team of 6 engineers
  * Work with Delta Lake, PySpark, Azure Data Factory, Terraform

Requirements: strong SQL, Python, system design, stakeholder communication.
""",
"""Data Platform Engineer (Contract, 6 months)
GreenGrid Energy - Hyderabad

We need someone who knows GCP: BigQuery, Dataflow, Pub/Sub, Cloud Composer. 4 to 6 years. Rate: Rs 1.8 lakh per month. Python and SQL are mandatory. Kubernetes knowledge is a bonus.

Posted 3 days ago | 42 applicants
""",
"""Analytics Engineer
LoopMart, Gurugram (On-site)

2-4 years of experience. 12 to 18 LPA.
Tools: dbt, Snowflake, SQL, Looker, Git.
You will turn raw data into clean models used by the business.

Benefits: health insurance, free lunch, learning budget
""",
"""ETL Developer
Sunrise Insurance Services, Chennai

Exp: 3-5 Years
Salary: As per industry standards

Skills required - Informatica, Oracle, PL/SQL, Unix shell scripting, SQL Server.
Location: Chennai (work from office, 5 days)
""",
"""Big Data Engineer | Kochi | Hybrid
Nimbus Telecom

6+ yrs. Hadoop, Hive, Spark, Scala, Kafka, HBase.
Budget up to 28 LPA for the right candidate.
Notice period: max 30 days.

Please do not call. Email only.
""",
"""Machine Learning Data Engineer
Vectorly AI (Series A startup), Remote

We are a 25 person startup building AI search. You will build ingestion pipelines for documents, manage embeddings in Qdrant and Postgres with pgvector, and keep data fresh. 2-5 years. Python, FastAPI, Airflow, Docker, AWS. Salary 20-30 LPA plus equity.
""",
"""DATA ENGINEER (AWS)
CloudNest Solutions
Noida / Delhi NCR

Experience 4 - 7 years
Package: 15 to 22 LPA

Key skills
AWS Glue, Redshift, Lambda, S3, Python, PySpark, SQL, CI/CD

Role: Develop and optimise ETL jobs. Support analysts.

Walk-in drive on Saturday 10 AM.
""",
]

raw = Path("raw")
raw.mkdir(exist_ok=True)

for i, text in enumerate(POSTS, start=1):
    (raw / f"job_{i:02d}.txt").write_text(text, encoding="utf-8")

print(f"Wrote {len(POSTS)} files to {raw.resolve()}")