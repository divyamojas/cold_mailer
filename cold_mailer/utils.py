import os
import logging
import base64
import mimetypes
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def create_message(sender, to=None, subject="(no subject)", message_text="", file=None, cc=None, bcc=None):
    """Construct a Gmail message (optional file attachment).

    Notes:
    - `to`/`cc`/`bcc` may be a single email string (e.g., "a@b.com") or a list.
    - Validates sender and at least one recipient early for clarity.
    """
    logger = logging.getLogger(__name__)
    if not to:
        logger.error("Missing recipient address (to)")
        raise ValueError("Recipient (to) address is required")
    if not sender:
        logger.error("Missing sender address")
        raise ValueError("Sender address is required")
    def _normalize_recipients(value):
        if value is None:
            return []
        if isinstance(value, (list, tuple, set)):
            # Normalize a list/tuple/set and strip whitespace
            return [str(x).strip() for x in value if str(x).strip()]
        # If a string is provided, split on commas
        return [x.strip() for x in str(value).split(',') if x.strip()]

    to_list = _normalize_recipients(to)
    cc_list = _normalize_recipients(cc)
    bcc_list = _normalize_recipients(bcc)

    if not (to_list or cc_list or bcc_list):
        raise ValueError("Recipient address required: provide at least one of to/cc/bcc.")

    msg = MIMEMultipart()
    if to_list:
        msg["To"] = ", ".join(to_list)
    if cc_list:
        msg["Cc"] = ", ".join(cc_list)
    if bcc_list:
        msg["Bcc"] = ", ".join(bcc_list)
    msg["From"] = sender
    msg["Subject"] = subject

    # Attach the HTML body (UTF-8)
    msg.attach(MIMEText(message_text, "html", "utf-8"))

    if file:
        if not os.path.isfile(file):
            logger.error("Attachment not found: %s", file)
            raise FileNotFoundError(f"Attachment file not found: {file}")

        # Detect MIME type; default to application/octet-stream if unknown
        ctype, encoding = mimetypes.guess_type(file)
        if ctype is None or encoding is not None:
            ctype = "application/octet-stream"
        maintype, subtype = ctype.split("/", 1)

        with open(file, "rb") as f:
            part = MIMEBase(maintype, subtype)
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename={os.path.basename(file)}"
            )
            msg.attach(part)

    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode("utf-8")
    logger.debug("Created message with subject '%s' to=%s cc=%s bcc=%s attachment=%s", subject, to_list, cc_list, bcc_list, bool(file))
    return {"raw": raw}


def create_email_body(
    recruiter_name,
    job_title,
    key_skill_or_quality,
    specific_aspect_of_company,
    company_name,
    user_full_name,
    contact_number,
    current_role,
    current_company,
    key_achievement,
    linkedin_url,
    github_url
):
    """Generate the HTML email body."""
    def _s(v):
        return "" if v is None else str(v)

    email_text = f"""<html>
                        <body style="font-family:Arial, sans-serif; line-height:1.5; color:#333;">
                            <p>Dear {_s(recruiter_name).title() or 'Hiring Manager'},</p>

                            <p>I came across the <b>{_s(job_title)}</b> role at <b>{_s(company_name).title()}</b> and it immediately caught my attention. 
                            Right now, I’m working as a {_s(current_role)} at {_s(current_company)}, where I’ve been focusing on {_s(key_skill_or_quality).lower()} 
                            and recently {_s(key_achievement)}.</p>

                            <p>What I really like about <b>{_s(company_name).title()}</b> is {_s(specific_aspect_of_company)}. 
                            It feels like the kind of place where my skills and drive could actually make an impact.</p>

                            <p>I’ve attached my resume with this mail for your reference, and I’d be glad to connect and share how my experience lines up with what you’re building. 
                            Let me know if we can set up a quick chat.</p>

                            <p>Best,<br/>
                            {_s(user_full_name)}<br/>
                            {_s(contact_number)}<br/>
                            
                            <a href="{_s(linkedin_url)}" target="_blank" style="text-decoration:none; margin-right:15px; color:#0a66c2;">
                            <img src="https://cdn-icons-png.flaticon.com/24/174/174857.png" 
                                alt="LinkedIn" style="vertical-align:middle; margin-right:4px;"/> LinkedIn
                            </a>
                            <a href="{_s(github_url)}" target="_blank" style="text-decoration:none; color:#333;">
                            <img src="https://cdn-icons-png.flaticon.com/24/25/25231.png" 
                                alt="GitHub" style="vertical-align:middle; margin-right:4px;"/> GitHub
                            </a>
                            </p>
                        </body>
                        </html>"""




    return email_text


def create_email_body_ctx(d):
    """Same as create_email_body but accepts a single dict.

    Expected keys: recruiter_name, job_title, key_skill_or_quality, specific_aspect_of_company,
    company_name, user_full_name, contact_number, current_role, current_company,
    key_achievement, linkedin_url, github_url
    """
    return create_email_body(
        d.get("recruiter_name"),
        d.get("job_title"),
        d.get("key_skill_or_quality"),
        d.get("specific_aspect_of_company"),
        d.get("company_name"),
        d.get("user_full_name"),
        d.get("contact_number"),
        d.get("current_role"),
        d.get("current_company"),
        d.get("key_achievement"),
        d.get("linkedin_url"),
        d.get("github_url"),
    )
