import pytest
from server.database import Database


@pytest.fixture
def db() -> Database:
    """Фикстура для создания чистой базы данных в памяти для каждого теста."""
    database = Database(":memory:")
    database.connect()
    database.initialize()
    yield database
    database.close()
