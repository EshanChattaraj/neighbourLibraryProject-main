import sys
import traceback
from pathlib import Path
# ensure project root on sys.path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.db.session import SessionLocal
from app.services.library_service import LibraryService

try:
    db = SessionLocal()
    svc = LibraryService(db)
    book = svc.create_book(
        title='Local Debug Book',
        authors=['Local Author'],
        categories=['Local'],
        isbn='9780009998887',
        published_year=2023,
        is_available=True,
    )
    print('Created book id', book.id)
except Exception as e:
    print('Exception during create_book:')
    traceback.print_exc()
finally:
    try:
        db.close()
    except:
        pass
