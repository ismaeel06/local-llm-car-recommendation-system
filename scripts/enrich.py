"""
Enrichment Script (Stub)
TODO: Add enrichment data from external APIs or scraped spec sheets
"""

import sqlite3
from pathlib import Path


def enrich_data(db_path: str):
    """
    Enrich car records with additional data:
    - safety_rating (from NCAP or local sources)
    - seating (passenger capacity)
    - boot_capacity (liters)
    - fuel_economy (km per liter)
    - reliability_score (0-10)
    - maintenance_cost_est (annual)
    
    TODO: Implement API calls or scraping logic
    """
    
    print(f"Enrichment for {db_path}")
    print("⚠️  This is a stub. Enrichment not yet implemented.")
    print("\nTo implement:")
    print("1. Call PakWheels API for specs (if available)")
    print("2. Scrape CarQuery API for international models")
    print("3. Use hardcoded lookup tables for common models")
    print("4. Update database schema to add new columns")
    
    # Example: Add columns (if not exist)
    conn = sqlite3.connect(db_path)
    
    alter_statements = [
        "ALTER TABLE cars ADD COLUMN seating INTEGER DEFAULT NULL;",
        "ALTER TABLE cars ADD COLUMN fuel_economy REAL DEFAULT NULL;",
        "ALTER TABLE cars ADD COLUMN safety_rating REAL DEFAULT NULL;",
        "ALTER TABLE cars ADD COLUMN reliability_score INTEGER DEFAULT NULL;",
    ]
    
    for stmt in alter_statements:
        try:
            conn.execute(stmt)
            print(f"✅ Added column: {stmt.split('ADD COLUMN')[1].split('DEFAULT')[0].strip()}")
        except sqlite3.OperationalError:
            pass  # Column already exists
    
    conn.commit()
    conn.close()
    
    print("\n💡 Tip: You can manually populate enrichment data or integrate APIs")


if __name__ == "__main__":
    db_path = "data/cars.sqlite"
    
    if not Path(db_path).exists():
        print(f"❌ Database not found at {db_path}")
        print("Run scripts/ingest.py first")
        exit(1)
    
    enrich_data(db_path)
