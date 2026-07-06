from app.db.base_class import Base

# Import all the models here so Alembic can discover them
from app.models.user import User
from app.models.repository import Repository
from app.models.review import Review
from app.models.issue import Issue  # noqa
