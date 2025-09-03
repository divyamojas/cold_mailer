import logging
from typing import Any, Dict
from .utils import create_email_body, create_email_body_ctx, create_message


def create_mail(
    sender_mail: str = "",
    user_full_name: str = "",
    contact_number: str = "",
    key_skill_or_quality: str = "",
    specific_aspect_of_company: str = "",
    recruiter_email: str = "",
    recruiter_name: str = "",
    job_title: str = "",
    company_name: str = "",
    filename: str = "",
    current_role: str = "",
    current_company: str = "",
    key_achievement: str = "",
    linkedin_url: str = "",
    github_url: str = "",
):
    """Backwards-compatible wrapper that delegates to create_mail_ctx.

    This removes duplicated subject/body logic and keeps a single implementation path.
    """
    data: Dict[str, Any] = {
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
    return create_mail_ctx(data)


def create_mail_ctx(d):
    """Build the Gmail API message using a single dict.

    Looks for these keys (values are accessed via .get):
      sender_mail, recruiter_email, recruiter_name, job_title, company_name,
      key_skill_or_quality, specific_aspect_of_company, user_full_name,
      contact_number, current_role, current_company, key_achievement,
      linkedin_url, github_url, filename
    """
    log = logging.getLogger(__name__)

    def _s(x):
        return "" if x is None else str(x)

    subj = f"Passionate about {_s(d.get('specific_aspect_of_company'))} | Applying for {_s(d.get('job_title'))} at {_s(d.get('company_name'))}"
    body_html = create_email_body_ctx(d)

    try:
        msg = create_message(
            d.get("sender_mail"),
            d.get("recruiter_email"),
            subj,
            body_html,
            d.get("filename"),
        )
    except Exception as e:
        log.exception("Failed to build message (ctx): %s", e)
        raise

    return msg
