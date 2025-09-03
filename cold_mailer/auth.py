import logging
from googleapiclient.discovery import build
from httplib2 import Http
from oauth2client import file, client, tools


def auth_setup():
    log = logging.getLogger(__name__)
    SCOPES = "https://www.googleapis.com/auth/gmail.send"
    try:
        log.debug("Initializing Gmail API auth flow")
        store = file.Storage("token.json")  # Store credentials locally to avoid repeated logins
        creds = store.get()
        if not creds or creds.invalid:
            log.info("Credentials missing or invalid; starting OAuth flow")
            flow = client.flow_from_clientsecrets("credentials.json", SCOPES)
            creds = tools.run_flow(flow, store)
        # Disable the discovery cache to reduce log noise
        gmail = build("gmail", "v1", http=creds.authorize(Http()), cache_discovery=False)
        log.debug("Gmail API service initialized successfully")
        return gmail
    except Exception as e:
        log.exception("Failed to setup Gmail auth: %s", e)
        raise
