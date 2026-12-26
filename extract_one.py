import os
from typing import Optional, List
from dotenv import dotenv_values
from pydantic import BaseModel
from google import genai
from google.genai import types

env = dotenv_values(".env")
client = genai.Client(api_key=env["GEMINI_API_KEY"])
MODEL = env["GEMINI_MODEL"]


class Job(BaseModel):
    job_title: str
    company: Optional[str] = None
    location: Optional[str] = None
    work_mode: Optional[str] = None  # remote, hybrid, onsite
    experience_min_years: Optional[float] = None
    experience_max_years: Optional[float] = None
    salary_min: Optional[float] = None
    salary_max: Optional[float] = None
    salary_currency: Optional[str] = None  # INR, AED, SGD, USD
    salary_period: Optional[str] = None  # year, month
    skills: List[str] = []


PROMPT = """Extract fields from this job post.
Rules:
- Return null for anything not stated. Never guess.
- Convert salary to plain numbers. 1 LPA = 100000 INR per year. 1 lakh = 100000.
- work_mode must be one of: remote, hybrid, onsite, or null.
- skills is a list of short tool or technology names.

Job post:
"""

text = open("raw/job_01.txt", encoding="utf-8").read()

response = client.models.generate_content(
    model=MODEL,
    contents=PROMPT + text,
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=Job,
    ),
)

job = Job.model_validate_json(response.text)
print(job.model_dump_json(indent=2))

u = response.usage_metadata
print("input tokens:", u.prompt_token_count, "output tokens:", u.candidates_token_count)