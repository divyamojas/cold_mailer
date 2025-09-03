Cold Mailer (Excel-only)
=======================

What this does
------------------------------
- I set one Excel file path and one PDF path in settings.py.
- The script reads the Excel, builds an email for each row, attaches the PDF, and sends using Gmail.
- If a row already has mail_sent=True, it skips it so I can safely run it again.

Performance improvements
------------------------
- Reuses a single Gmail API client for all sends in a run (much faster than re-auth per email)
- Writes Excel updates once at the end instead of saving after every row
- Faster Excel parsing using iter_rows and fewer cell() calls

Files I use
-----------
- Set these in cold_mailer/settings.py:
  - EXCEL_PATH = "data/excel/targets.xlsx"
  - PDF_PATH   = "data/pdf/resume.pdf"

Project files (quick tour)
-------------------------
- cold_mailer/app.py — tiny entrypoint that sets up logging and runs it
- cold_mailer/bulk_mailer.py — grabs files, loops Excel rows, marks mail_sent
- cold_mailer/excel.py — reads Meta + Recipients from the workbook
- cold_mailer/compose.py — builds subject + HTML body, then the message
- cold_mailer/send.py — calls Gmail API and logs results
- cold_mailer/auth.py — handles OAuth (first run asks you to allow access)
- cold_mailer/utils.py — small helpers for MIME + HTML body
- cold_mailer/settings.py — just two paths: EXCEL_PATH and PDF_PATH
- tools/generate_excel_template.py — creates a starter Excel
- tools/validate_excel.py — quick check that your Excel looks okay
- ColdMailer.py — just runs the package (so `python ColdMailer.py` works)

Setup (how I did it)
--------------------
1) Make a venv and install deps
   - python3 -m venv venv
   - source venv/bin/activate
   - pip install openpyxl google-api-python-client oauth2client
2) Get Gmail API creds
   - Put credentials.json in the project root
   - On first run, a browser opens to authorize; token.json is saved automatically
3) Put files in place
   - Excel: store your workbook and set EXCEL_PATH
   - PDF: store your resume and set PDF_PATH

Excel format I’m using
----------------------
- Sheet: Meta (row 1 is headers, row 2 has my info)
  - sender_mail, user_full_name, contact_number, linkedin_url, github_url
- Sheet: Recipients (row 1 headers, rows start at 2)
  - recruiter_name, recruiter_email, company_name, job_title, specific_aspect_of_company,
    current_role, current_company, key_skill_or_quality, key_achievement, mail_sent
  - mail_sent starts blank; the script sets it to True only when send works

Run it
------
- python ColdMailer.py
- or: python -m cold_mailer

Logs (handy for debugging)
--------------------------
- Show more logs: COLD_MAILER_LOG_LEVEL=DEBUG python -m cold_mailer
- It logs who it’s sending to and the Gmail message id

Little notes
------------
- If a row has no recruiter_email, I skip it (mail_sent stays blank)
- If a row already says mail_sent=True, I don’t touch it
- Change paths in cold_mailer/settings.py whenever you want

Git ignore stuff
----------------
- I don’t commit credentials.json or token.json
- I ignore Python caches, venv/, .DS_Store, and Excel lock files
