import pytest


@pytest.fixture(autouse=True)
def empty_job_queues():
    """Override the job queue fixture to do nothing."""
    pass

@pytest.fixture(scope="session", autouse=True)
def opensearch():
    """Override the opensearch fixture to do nothing."""
    pass

@pytest.fixture(autouse=True)
def db():
    """Override db fixture."""
    pass

@pytest.fixture(autouse=True)
def sync_db():
    """Override sync_db fixture."""
    pass

@pytest.fixture(scope="session")
def connection():
    pass

@pytest.fixture(scope="session")
def sync_connection():
    pass
