"""Shared pytest fixtures for the NovaCart test suite."""

import pytest
from django.core.cache import cache


@pytest.fixture(autouse=True)
def _clear_cache():
    """Keep throttling counters from leaking between tests."""
    cache.clear()
    yield
    cache.clear()
