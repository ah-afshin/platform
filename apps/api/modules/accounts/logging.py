import logging
import re
from datetime import UTC, datetime


def authorization_denied(*, actor: str, action: str, target: str) -> None:
    logging.getLogger("platform.authorization").warning(
        "authorization outcome=denied actor=%s action=%s object=%s timestamp=%s",
        actor,
        action,
        target,
        datetime.now(UTC).isoformat(),
    )


class RedactAuthQuery(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        # Django's development server otherwise logs OIDC authorization codes.
        message = record.getMessage()
        record.msg = re.sub(r"(/auth/[^\s?\"]*)\?[^\s\"]*", r"\1?[redacted]", message)
        record.args = ()
        return True
