import time

from django.conf import settings
from django.core.exceptions import ValidationError
from django.http import HttpRequest

from modules.accounts.models import Account


def current_account(request: HttpRequest) -> Account | None:
    if not settings.IDENTITY_ENABLED:
        return None
    expires = request.session.get("identity_expires", 0)
    if not isinstance(expires, int) or expires <= time.time():
        return None
    account_id = request.session.get("account_id")
    if not account_id:
        return None
    try:
        account = Account.objects.filter(pk=account_id, is_active=True).first()
    except ValidationError:
        return None
    if account:
        request.session.set_expiry(1800)
    return account
