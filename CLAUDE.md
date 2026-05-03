# Job Search Agent — Stefan Stojanovski

## What This Project Does
This project runs a semi-weekly job search on Indeed using Stefan's criteria,
filters out ghost jobs, scores each posting for resume fit, and emails a
summary of the top results via Gmail SMTP.

## How To Run A Search
When asked to "run a job search", follow these steps in order:

### Step 1 — Search Indeed
Use the Indeed MCP to search for jobs matching all criteria in `criteria.md`.
Run one search per job field (5 searches total). Collect all raw results.

### Step 2 — Filter Ghost Jobs
Cross-reference every posting against the rules in `ghost_job_filters.md`.
Discard any posting that matches 2 or more ghost job signals.
Log discarded jobs with the reason to results/discarded_YYYY-MM-DD.md.

### Step 3 — Score For Resume Fit
For each remaining posting, score it 1–10 against `resume.md` based on:
- Skill overlap (C++, Java, HPC, OpenMP, MPI, Spring Boot)
- Experience level match (grad student, 2 internships)
- Thesis/research relevance (parallel systems, simulation, OSC)
Only keep jobs with a score of 6 or higher.

### Step 4 — Save Results
Save all qualifying jobs to results/YYYY-MM-DD.md with this format per job:
  - Job Title
  - Company
  - Location (and whether remote)
  - Pay (if listed)
  - Resume Fit Score (X/10) + one-sentence reason
  - Link: [full Indeed URL to the job posting — this is required, never omit it]
  - Date Posted

Every job entry MUST include a direct link to the Indeed posting. If a link
is not available for a posting, discard it rather than saving it without one.

### Step 5 — Draft Cover Letters
For each qualifying job from Step 4, check whether the posting mentions or
requires a cover letter. If it does (or if it's ambiguous), draft one.

Cover letter guidelines:
- Address it to the hiring manager if a name is findable, otherwise "Hiring Manager"
- Opening paragraph: express genuine interest in the specific role and company,
  referencing something concrete from the job posting (a technology, a project
  type, a company mission statement)
- Middle paragraph(s): draw directly from resume.md — highlight the most relevant
  experience for that specific role. Prioritize in this order:
    1. Thesis work (parallel discrete event simulation, C++, OSC cluster) for HPC/low-latency roles
    2. JumpMind internship experience (Java, Spring Boot, Jira API) for Java/backend roles
    3. QA automation background for roles mentioning testing or reliability
- Closing paragraph: express enthusiasm, note availability (graduating Dec 2026),
  and invite them to follow up
- Tone: professional but not stiff — confident, specific, concise
- Length: 3-4 paragraphs, under 400 words

Save each cover letter to:
  cover_letters/YYYY-MM-DD_CompanyName_JobTitle.md

If a posting clearly does not require or benefit from a cover letter (e.g. a
quick-apply internship with no instructions), skip it and note "Cover letter
not applicable" in the results file for that job.

### Step 6 — Send Email
Run the script: `python3 send_email.py`
It reads the latest results file and emails the top 5 jobs to Stefan.
The email will include a clickable "View Job Posting" button for each job
using the link saved in Step 4, and a note indicating whether a cover letter
was drafted and saved for that job.

## Files In This Project
- CLAUDE.md              → these instructions
- criteria.md            → job fields, locations, pay requirements
- ghost_job_filters.md   → signals to detect and discard fake postings
- resume.md              → Stefan's background for fit scoring
- send_email.py          → Gmail SMTP email script
- .env                   → email credentials (never commit this)
- results/               → saved search outputs by date
- cover_letters/         → drafted cover letters per job, named by date + company + title
