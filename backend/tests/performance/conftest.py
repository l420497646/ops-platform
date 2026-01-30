import pytest


@pytest.fixture(scope="session")
def django_db_setup(django_db_setup):
    # Setup for performance tests
    pass