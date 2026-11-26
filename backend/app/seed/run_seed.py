"""
Shiksha Nigrani - Seed Runner
"""
import sys
import os

# Ensure backend root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from app.core.database import SessionLocal
from app.seed.patna_pilot_data import seed_patna_pilot


def main():
    db = SessionLocal()
    try:
        seed_patna_pilot(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
