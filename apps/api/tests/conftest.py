from collections.abc import Iterator

import pytest
from django.test import override_settings


@pytest.fixture
def local_identity() -> Iterator[None]:
    with override_settings(IDENTITY_ENABLED=True):
        yield
