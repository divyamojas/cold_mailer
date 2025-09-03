"""
Quick validator for the optimized Excel format.

Usage example:
  python tools/validate_excel.py data/excel/my_targets.xlsx

Outputs:
- Meta sheet headers and values (sender_mail, user_full_name, contact_number, linkedin_url, github_url)
- Recipients headers
- Counts: total rows, rows already sent (mail_sent=True), and rows missing recipient email
"""
import sys
import logging
import openpyxl


def normalize(s):
    return "" if s is None else str(s).strip()


def build_header_map(ws):
    header_map = {}
    for c in range(1, ws.max_column + 1):
        v = ws.cell(row=1, column=c).value
        if isinstance(v, str) and v.strip():
            header_map[normalize(v).lower()] = c
    return header_map


def main(path: str):
    logger = logging.getLogger(__name__)
    try:
        wb = openpyxl.load_workbook(path)
    except Exception as e:
        logger.exception("Failed to open workbook: %s", e)
        return 1

    if 'Meta' not in wb.sheetnames or 'Recipients' not in wb.sheetnames:
        logger.error("Workbook must contain 'Meta' and 'Recipients' sheets")
        return 1

    ws_meta = wb['Meta']
    ws_rec = wb['Recipients']
    meta_headers = build_header_map(ws_meta)
    rec_headers = build_header_map(ws_rec)
    print('Mode: Meta/Recipients (optimized)')
    print('Meta headers:', sorted(meta_headers.keys()))
    print('Recipient headers:', sorted(rec_headers.keys()))

    # Meta values (row 2)
    def mh(name):
        return ws_meta.cell(row=2, column=meta_headers.get(name, 0)).value if name in meta_headers else None
    meta = {
        'sender_mail': mh('sender_mail'),
        'user_full_name': mh('user_full_name'),
        'contact_number': mh('contact_number'),
        'linkedin_url': mh('linkedin_url'),
        'github_url': mh('github_url'),
    }
    print('Meta row:', meta)

    # Relevant columns
    def find_col(headers, candidates, default=None):
        for name in candidates:
            if name in headers:
                return headers[name]
        return default

    email_col = find_col(rec_headers, ['recruiter email', 'recruiter_email', 'email', 'mail'])
    sent_col = find_col(rec_headers, ['mail_sent'])

    missing_email_rows = []
    total_rows = 0
    sent_rows = 0
    for r in range(2, ws_rec.max_row + 1):
        total_rows += 1
        if sent_col and ws_rec.cell(row=r, column=sent_col).value:
            sent_rows += 1
            continue
        email = normalize(ws_rec.cell(row=r, column=email_col).value) if email_col else ''
        if not email:
            missing_email_rows.append(r)

    print('\nSummary:')
    print(f'  Total rows (from row 2): {total_rows}')
    print(f'  Marked sent (mail_sent=True): {sent_rows}')
    print(f'  Pending: {total_rows - sent_rows}')
    print(f'  Missing recipient email: {len(missing_email_rows)} rows')
    if missing_email_rows:
        print('  Rows missing email:', missing_email_rows)
    return 0


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(name)s | %(message)s')
    path = sys.argv[1] if len(sys.argv) > 1 else 'sample_recipients.xlsx'
    raise SystemExit(main(path))
