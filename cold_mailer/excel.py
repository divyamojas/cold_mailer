import logging
import openpyxl


def _normalize(s):
    return "" if s is None else str(s).strip()


def _build_header_map(worksheet):
    """Return a mapping of normalized header name to column index (1-based).

    Uses direct access to the first row for fewer cell() calls.
    """
    header_map = {}
    for idx, cell in enumerate(worksheet[1], start=1):
        v = cell.value
        if isinstance(v, str) and v.strip():
            header_map[_normalize(v).lower()] = idx
    return header_map
    


def load_meta_and_recipients(excel_filename: str):
    """Load a workbook with two sheets (Meta and Recipients).

    Meta: a single row with sender details (sender_mail, user_full_name, contact_number, linkedin_url, github_url)
    Recipients: multiple rows for contacts and jobs, plus an optional mail_sent column to mark success.
    """
    log = logging.getLogger(__name__)

    wb = openpyxl.load_workbook(excel_filename)
    try:
        meta_ws = wb["Meta"]
    except KeyError:
        log.error("'Meta' sheet not found in %s", excel_filename)
        raise
    try:
        rec_ws = wb["Recipients"]
    except KeyError:
        log.error("'Recipients' sheet not found in %s", excel_filename)
        raise

    # Read Meta sheet (row 2 contains values)
    meta_heads = _build_header_map(meta_ws)
    if not meta_heads:
        raise ValueError("Meta sheet must have a header row")

    def mh(name):
        key = name.lower()
        if key not in meta_heads:
            raise KeyError(f"Meta column missing: {name}")
        return meta_heads[key]

    meta_row = 2
    meta = {
        "sender_mail": meta_ws.cell(row=meta_row, column=mh("sender_mail")).value,
        "user_full_name": meta_ws.cell(row=meta_row, column=mh("user_full_name")).value,
        "contact_number": meta_ws.cell(row=meta_row, column=mh("contact_number")).value,
        "linkedin_url": meta_ws.cell(row=meta_row, column=mh("linkedin_url")).value,
        "github_url": meta_ws.cell(row=meta_row, column=mh("github_url")).value,
    }

    # Read Recipients rows
    rec_heads = _build_header_map(rec_ws)
    if not rec_heads:
        raise ValueError("Recipients sheet must have a header row")

    def rh(*names, default=None):
        for nm in names:
            key = nm.lower()
            if key in rec_heads:
                return rec_heads[key]
        return default

    # Optional mail_sent status column
    status_col = rh("mail_sent", default=None)

    # Relevant columns (accepts common header variants)
    col_map = {
        "recruiter_name": rh("recruiter_name", "recruiter name", "name"),
        "recruiter_email": rh("recruiter_email", "recruiter email", "email"),
        "company_name": rh("company_name", "company name", "company"),
        "job_title": rh("job_title", "job title", "role"),
        "specific_aspect_of_company": rh("specific_aspect_of_company", "aspect", "why company"),
        "current_role": rh("current_role", "role current", "your role"),
        "current_company": rh("current_company", "company current", "your company"),
        "key_skill_or_quality": rh("key_skill_or_quality", "skill", "skills", "quality"),
        "key_achievement": rh("key_achievement", "achievement", "accomplishment"),
    }

    rows = []
    row_nums = []
    # Pre-compute zero-based indices for faster tuple access from iter_rows
    z_status = (status_col - 1) if status_col else None
    z_map = {k: (c - 1) if c else None for k, c in col_map.items()}

    for offset, row in enumerate(
        rec_ws.iter_rows(min_row=2, max_row=rec_ws.max_row, values_only=True), start=0
    ):
        excel_row_number = 2 + offset
        # Skip rows already marked as mailed
        if z_status is not None and row[z_status]:
            continue
        # Require a recipient email; otherwise skip
        z_email = z_map.get("recruiter_email")
        email_val = row[z_email] if (z_email is not None) else None
        if not email_val:
            continue
        one = {k: (row[idx] if idx is not None else None) for k, idx in z_map.items()}
        rows.append(one)
        row_nums.append(excel_row_number)

    return {
        "meta": meta,
        "recipients": rows,       # Preserve key names for downstream callers
        "row_numbers": row_nums,  # Preserve key names for downstream callers
        "status_col": status_col,
        "workbook": wb,
        "sheet_name": "Recipients",
    }
