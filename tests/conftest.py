import os
from pathlib import Path
import sys

# Use an in-memory SQLite database for tests so repeated runs remain isolated
os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

# Ensure the backend package is importable when running tests from the project root
ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))
