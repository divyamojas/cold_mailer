"""
Generate a clean Excel template for cold_mailer with the expected layout.

Usage:
  python tools/generate_excel_template.py [output.xlsx]
Defaults to 'sample_recipients.xlsx' if not provided.
"""
import sys
import logging
import openpyxl
from openpyxl.styles import Font


RECIPIENT_HEADERS = [
    'Recruiter Name',
    'Recruiter Email',
    'Company Name',
    'Job Title',
    'Specific Aspect Of Company',
    'Current Role',
    'Current Company',
    'Key Skill Or Quality',
    'Key Achievement',
    'mail_sent',
]


def build_workbook():
    wb = openpyxl.Workbook()
    ws_meta = wb.active
    ws_meta.title = 'Meta'
    ws_meta.append(['sender_mail', 'user_full_name', 'contact_number', 'linkedin_url', 'github_url'])
    for col in range(1, 6):
        ws_meta.cell(row=1, column=col).font = Font(bold=True)
    ws_meta.append(['your.email@gmail.com', 'Your Name', '+1-555-555-5555', 'https://linkedin.com/in/your', 'https://github.com/your'])

    ws_rec = wb.create_sheet('Recipients')
    ws_rec.append(RECIPIENT_HEADERS)
    for col in range(1, len(RECIPIENT_HEADERS) + 1):
        ws_rec.cell(row=1, column=col).font = Font(bold=True)

    sample_rows = [
        ['Alex Recruiter', 'alex.recruiter@example.com', 'Acme Corp', 'Backend Engineer', 'Open-source culture', 'Software Engineer', 'Tech Co', 'Distributed systems', 'Scaled service X to Y', None],
        ['Jamie Hiring', 'jamie.hiring@example.com', 'DataWorks', 'Data Scientist', 'Data-driven mission', 'Data Analyst', 'Analytics Inc', 'Machine learning', 'Built ML model for Z', None],
    ]
    for row in sample_rows:
        ws_rec.append(row)

    return wb


def main(out_path: str):
    logger = logging.getLogger(__name__)
    try:
        wb = build_workbook()
        wb.save(out_path)
        print(f'Template written: {out_path}')
    except Exception as e:
        logger.exception("Failed to write template: %s", e)
        return 1
    return 0


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(name)s | %(message)s')
    path = sys.argv[1] if len(sys.argv) > 1 else 'sample_recipients_optimized.xlsx'
    raise SystemExit(main(path))
