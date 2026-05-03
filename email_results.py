"""
email_results.py
Reads the most recent job search results file and emails the top 10 jobs
to Stefan via Gmail SMTP.

Setup (one time only):
  1. Create a .env file in this directory with:
       GMAIL_ADDRESS=your.email@gmail.com
       GMAIL_APP_PASSWORD=your_16_char_app_password
       RECIPIENT_EMAIL=your.email@gmail.com

  2. To get a Gmail App Password:
       - Go to myaccount.google.com/security
       - Enable 2-Step Verification if not already on
       - Search "App Passwords" → create one named "Job Search"
       - Paste the 16-character password into .env
"""

import os
import glob
import smtplib
import re
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

GMAIL_ADDRESS      = os.getenv("GMAIL_ADDRESS")
GMAIL_APP_PASSWORD = os.getenv("GMAIL_APP_PASSWORD")
RECIPIENT_EMAIL    = os.getenv("RECIPIENT_EMAIL", GMAIL_ADDRESS)


def find_latest_results():
    """Find the most recently created results file."""
    files = glob.glob("results/20*.md")
    if not files:
        raise FileNotFoundError("No results files found in results/ directory.")
    return max(files)


def parse_top_jobs(filepath, top_n=10):
    """
    Extract the top N jobs sorted by fit score.
    ALL jobs are included regardless of cover letter status.
    """
    with open(filepath, "r") as f:
        content = f.read()

    blocks = re.split(r'\n---\n|\n## Job \d+', content)
    jobs = [b.strip() for b in blocks if b.strip() and "# Job Search Results" not in b]

    def extract_score(block):
        match = re.search(r'Score[:\s]+(\d+)/10', block, re.IGNORECASE)
        return int(match.group(1)) if match else 0

    jobs.sort(key=extract_score, reverse=True)
    return jobs[:top_n]


def extract_link(block):
    """Pull the Indeed job posting URL out of a job block."""
    md_link = re.search(r'\[.*?\]\((https?://[^\)]+)\)', block)
    if md_link:
        return md_link.group(1)
    bare_link = re.search(r'(?:Link|URL)[:\s]+\s*(https?://\S+)', block, re.IGNORECASE)
    if bare_link:
        return bare_link.group(1)
    return None


def get_cover_letter_badge(job):
    """
    Return a badge HTML string based on cover letter status.
    This is purely cosmetic — never affects which jobs are included.
    """
    company_match = re.search(r'Company[:\s]+(.+)', job, re.IGNORECASE)
    if not company_match:
        return ""

    company_name = company_match.group(1).strip()
    cl_matches = glob.glob(f"cover_letters/*{company_name[:10]}*.md")

    if cl_matches:
        return (
            '<span style="display:inline-block;margin-left:8px;padding:3px 8px;'
            'background:#27ae60;color:#fff;font-family:sans-serif;'
            'font-size:11px;border-radius:3px;">✍️ Cover Letter Drafted</span>'
        )
    elif "not applicable" in job.lower():
        return (
            '<span style="display:inline-block;margin-left:8px;padding:3px 8px;'
            'background:#95a5a6;color:#fff;font-family:sans-serif;'
            'font-size:11px;border-radius:3px;">Cover Letter N/A</span>'
        )
    return ""


def build_email_html(jobs, results_file):
    """Build a clean HTML email body from job blocks."""
    date_str = datetime.now().strftime("%B %d, %Y")
    header = f"""
    <h2 style="font-family:sans-serif;color:#1a1a2e;">
      🔍 Job Search Results — {date_str}
    </h2>
    <p style="font-family:sans-serif;color:#555;">
      Here are your top {len(jobs)} matches from today's search.
      Full results: <code>{results_file}</code>
    </p>
    <hr>
    """

    job_html = ""
    for i, job in enumerate(jobs, 1):
        link = extract_link(job)
        cover_letter_badge = get_cover_letter_badge(job)

        # Build detail lines, skipping raw link lines (replaced by button below)
        lines = job.strip().split("\n")
        detail_lines = []
        for l in lines:
            if not l.strip():
                continue
            if re.match(r'^\s*[-*]?\s*(?:Link|URL)[:\s]', l, re.IGNORECASE):
                continue
            if re.match(r'^\s*https?://', l.strip()):
                continue
            if ":" in l:
                key, *rest = l.lstrip("- ").split(":")
                detail_lines.append(
                    f"<strong>{key.strip()}:</strong> {':'.join(rest).strip()}"
                )
            else:
                detail_lines.append(l.strip())

        formatted = "<br>".join(detail_lines)

        if link:
            button_html = (
                f'<a href="{link}" target="_blank"'
                ' style="display:inline-block;margin-top:12px;padding:8px 18px;'
                'background:#4a90d9;color:#fff;font-family:sans-serif;'
                'font-size:13px;font-weight:bold;text-decoration:none;border-radius:4px;">'
                f'View Job Posting →</a>{cover_letter_badge}'
            )
        else:
            button_html = (
                '<p style="font-family:sans-serif;font-size:12px;color:#e74c3c;">'
                f'⚠️ No link available</p>{cover_letter_badge}'
            )

        job_html += f"""
        <div style="margin-bottom:24px;padding:16px;background:#f9f9f9;
                    border-left:4px solid #4a90d9;border-radius:4px;">
          <p style="font-family:sans-serif;font-size:13px;color:#333;margin:0;">
            <strong style="font-size:15px;color:#1a1a2e;">#{i}</strong><br><br>
            {formatted}
          </p>
          {button_html}
        </div>
        """

    footer = """
    <p style="font-family:sans-serif;font-size:12px;color:#aaa;margin-top:32px;">
      Sent by your Claude Code job search agent.
    </p>
    """
    return header + job_html + footer


def send_email(subject, html_body):
    """Send the email via Gmail SMTP."""
    if not GMAIL_ADDRESS or not RECIPIENT_EMAIL or not GMAIL_APP_PASSWORD:
        raise ValueError(
            "Missing credentials. Make sure .env has GMAIL_ADDRESS RECIPIENT_EMAIL, and GMAIL_APP_PASSWORD."
        )

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"]    = GMAIL_ADDRESS
    msg["To"]      = RECIPIENT_EMAIL
    msg.attach(MIMEText(html_body, "html"))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(GMAIL_ADDRESS, GMAIL_APP_PASSWORD)
        server.sendmail(GMAIL_ADDRESS, RECIPIENT_EMAIL, msg.as_string())

    print(f"✅ Email sent to {RECIPIENT_EMAIL}")


if __name__ == "__main__":
    results_file = find_latest_results()
    print(f"📄 Reading results from: {results_file}")

    jobs = parse_top_jobs(results_file, top_n=10)
    if not jobs:
        print("⚠️  No jobs found in results file. Nothing to send.")
        exit(0)

    print(f"📬 Sending top {len(jobs)} jobs...")
    html = build_email_html(jobs, results_file)
    date_str = datetime.now().strftime("%b %d")
    send_email(f"🔍 Job Search Results — {date_str} ({len(jobs)} matches)", html)
