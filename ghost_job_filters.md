# Ghost Job Detection Rules

Discard any job posting that matches 2 or more of the following signals:

## Signal 1 — Vague Job Description
The posting lacks specific responsibilities or qualifications.
Examples of vague language: "assist with various tasks", "support the team",
"work on exciting projects", no mention of specific tools or tech stack.

## Signal 2 — Posted Over 30 Days Ago
If the posting date is more than 30 days before today's date, discard it.
Always note the posting date in results.

## Signal 3 — Not Listed On Company Website
If the job is only found on Indeed and not on the company's own careers page,
flag it. (Check the company name + "careers" or "jobs" if verifiable.)

## Signal 4 — Repetitive Reposting
If the same role at the same company appears multiple times with no changes,
count it once and flag it.

## Signal 5 — Boilerplate / Buzzword Heavy
Listings that consist mostly of generic phrases with no substance.
Examples: "fast-paced environment", "rockstar developer", "ninja coder",
"self-starter", "wear many hats" — especially when these dominate the post
with no technical specifics.

## How To Score
- 0–1 signals matched → Keep the job
- 2+ signals matched  → Discard and log to results/discarded_YYYY-MM-DD.md
