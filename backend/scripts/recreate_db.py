from app.db.session import engine
from app.db.base import Base

Base.metadata.create_all(bind=engine)
print('Created DB schema via recreate_db.py')
