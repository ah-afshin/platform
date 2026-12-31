from uuid import UUID

from modules.accounts.models import Account
from modules.accounts.services import authorize_staff as authorize_staff
from modules.accounts.session import current_account as current_account


def instructor_eligible(account_id: UUID) -> bool:
    return Account.objects.filter(pk=account_id, is_active=True, instructor_eligible=True).exists()
