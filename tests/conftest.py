import pytest


@pytest.fixture
def ctx() -> dict:
    """Mutable context dict shared across steps within one scenario."""
    return {}
