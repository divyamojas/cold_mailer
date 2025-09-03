import logging
from typing import Any, Dict, Optional

from .compose import create_mail, create_mail_ctx
from .auth import auth_setup


def send_mail(
    sender_mail: str = "",
    user_full_name: str = "",
    contact_number: str = "",

    recruiter_name: str = "",
    recruiter_email: str = "",
    job_title: str = "",
    company_name: str = "",
    current_role: str = "",
    current_company: str = "",
    key_skill_or_quality: str = "",
    specific_aspect_of_company: str = "",
    filename: str = "",
    key_achievement: str = "",
    linkedin_url: str = "",
    github_url: str = "",
    *,
    gmail: Optional[Any] = None,
) -> bool:
    """Send a single email.

    Performance: accepts an optional pre-initialized `gmail` client so callers
    can reuse one API service across many sends (avoids repeated auth).
    """
    log = logging.getLogger(__name__)

    # Lazily initialize Gmail client if not provided (backwards-compatible)
    if gmail is None:
        try:
            gmail = auth_setup()
        except Exception as e:
            log.error("Auth setup failed; cannot send email: %s", e)
            return False

    # Placeholder for potential production use
    # message = create_mail()

    # Require a recipient email; otherwise skip
    if not recruiter_email or not str(recruiter_email).strip():
        log.warning("Skipping row: missing recipient email")
        return False

    # Compose the email payload using a simple dict
    try:
        log.debug("Composing email to %s", recruiter_email)
        ctx: Dict[str, Any] = {
            "sender_mail": sender_mail,
            "user_full_name": user_full_name,
            "contact_number": contact_number,
            "key_skill_or_quality": key_skill_or_quality,
            "specific_aspect_of_company": specific_aspect_of_company,
            "recruiter_email": recruiter_email,
            "recruiter_name": recruiter_name,
            "job_title": job_title,
            "company_name": company_name,
            "filename": filename,
            "current_role": current_role,
            "current_company": current_company,
            "key_achievement": key_achievement,
            "linkedin_url": linkedin_url,
            "github_url": github_url,
        }
        message = create_mail_ctx(ctx)
    except Exception as e:
        log.exception("Error creating email payload for %s: %s", recruiter_email, e)
        return False

    # Send the message
    try:
        resp = gmail.users().messages().send(userId="me", body=message).execute()
        log.info("Email sent to %s. Message Id: %s", recruiter_email, resp.get("id"))
        return True
    except Exception as e:
        log.exception("Error sending email to %s: %s", recruiter_email, e)
        return False


def send_mail_ctx(d: Dict[str, Any], *, gmail: Optional[Any] = None) -> bool:
    """Thin wrapper around send_mail that accepts a dict and optional gmail client."""
    return send_mail(
        sender_mail=d.get("sender_mail", ""),
        user_full_name=d.get("user_full_name", ""),
        contact_number=d.get("contact_number", ""),
        recruiter_name=d.get("recruiter_name", ""),
        recruiter_email=d.get("recruiter_email", ""),
        job_title=d.get("job_title", ""),
        company_name=d.get("company_name", ""),
        current_role=d.get("current_role", ""),
        current_company=d.get("current_company", ""),
        key_skill_or_quality=d.get("key_skill_or_quality", ""),
        specific_aspect_of_company=d.get("specific_aspect_of_company", ""),
        filename=d.get("filename", ""),
        key_achievement=d.get("key_achievement", ""),
        linkedin_url=d.get("linkedin_url", ""),
        github_url=d.get("github_url", ""),
        gmail=gmail,
    )
