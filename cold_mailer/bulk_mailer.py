import logging
import os
from typing import Optional, Any

from .excel import load_meta_and_recipients
from .settings import EXCEL_PATH, PDF_PATH
from .send import send_mail_ctx
from .auth import auth_setup


def excel_mailer(excel_path: Optional[str] = None, pdf_path: Optional[str] = None, *, gmail: Optional[Any] = None):
    """Bulk sender (simple and beginner-friendly).

    Steps:
    - Read a single Excel file (Meta + Recipients)
    - Optionally attach a PDF
    - Send emails and mark mail_sent=True on success
    """

    log = logging.getLogger(__name__)
    # Use provided paths or fall back to defaults
    excel_path = excel_path or EXCEL_PATH
    pdf_path = pdf_path or PDF_PATH

    if not os.path.isfile(excel_path):
        log.error("Excel file not found: %s", excel_path)
        return

    log.info("Using Excel workbook: %s", excel_path)
    # Assumes a two-sheet workbook (Meta and Recipients)
    try:
        bundle = load_meta_and_recipients(excel_path)

        meta = bundle["meta"]
        sender_mail = meta.get("sender_mail")
        user_full_name = meta.get("user_full_name")
        contact_number = meta.get("contact_number")
        linkedin_url = meta.get("linkedin_url")
        github_url = meta.get("github_url")

        workbook = bundle["workbook"]
        worksheet = workbook[bundle["sheet_name"]]
        status_col = bundle.get("status_col")
        row_numbers = bundle.get("row_numbers", [])
        recipients = bundle.get("recipients", [])
    except Exception as e:
        log.error("Failed to load Meta/Recipients sheets from %s: %s", excel_path, e)
        return

    count = 0
    dirty = False
    # Attachment is optional
    attachment_path = pdf_path if (pdf_path and os.path.isfile(pdf_path)) else None
    if attachment_path:
        log.info("Using attachment: %s", attachment_path)
    else:
        log.warning("No PDF attachment found at %s; sending without attachment", pdf_path)
        
    log.info("Found %s recipients to process", len(recipients))

    # Initialize Gmail API client once for the whole run (performance)
    if gmail is None:
        try:
            gmail = auth_setup()
        except Exception as e:
            log.error("Failed to initialize Gmail client: %s", e)
            return

    if recipients:
        for i, rec in enumerate(recipients):
            to_addr = rec.get("recruiter_email")
            log.debug("Processing row %s -> to=%s", row_numbers[i] if i < len(row_numbers) else None, to_addr)
            ctx = {
                **meta,
                **rec,
                "sender_mail": sender_mail,
                "user_full_name": user_full_name,
                "contact_number": contact_number,
                "linkedin_url": linkedin_url,
                "github_url": github_url,
                "filename": attachment_path,
            }
            mail_sent = send_mail_ctx(ctx, gmail=gmail)
            if status_col:
                row_idx = row_numbers[i] if i < len(row_numbers) else None
                try:
                    if row_idx and mail_sent:
                        # Mark True only when the email is sent; otherwise leave blank
                        worksheet.cell(row=row_idx, column=status_col).value = True
                        dirty = True
                except Exception as e:
                    log.error("Failed to write status for row %s: %s", row_idx, e)
            if mail_sent:
                count += 1
    else:
        log.info("No recipients to process.")

    if count > 0:
        log.info("Congrats! %s mails sent successfully just now.", count)
        # Persist all successful status updates once, at the end (faster than saving per-row)
        if dirty:
            try:
                workbook.save(excel_path)
                log.debug("Workbook saved with updated mail_sent statuses")
            except Exception as e:
                log.error("Failed to save workbook %s: %s", excel_path, e)
    else:
        log.warning("No mails were sent. Please check the Excel sheet for details.")
