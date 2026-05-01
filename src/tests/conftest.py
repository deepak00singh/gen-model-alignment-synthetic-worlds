import sys
import os
from pathlib import Path
import pytest

# Ensure the project root is on the path so `src` is importable
ROOT = Path(__file__).parent.parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.api.app import create_app
from src.api.extensions import db

@pytest.fixture
def app():
    os.environ['FLASK_ENV'] = 'dev'
    app = create_app('dev', init_db=False)
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"
    })

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()
