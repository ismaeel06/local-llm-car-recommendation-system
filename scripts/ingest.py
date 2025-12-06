"""
Data Ingestion Script
Cleans and normalizes OLX car dataset CSV into SQLite database
"""

import pandas as pd
import sqlite3
import re
import json
from pathlib import Path
from datetime import datetime


def clean_price(price_str):
    """Extract numeric price from string, handle various formats"""
    if pd.isna(price_str):
        return None
    # Remove currency symbols and commas
    price_str = str(price_str).replace(',', '').replace('Rs', '').replace('PKR', '').strip()
    try:
        return float(price_str)
    except:
        return None


def clean_kms(km_str):
    """Extract numeric KMs from string"""
    if pd.isna(km_str):
        return None
    km_str = str(km_str).replace(',', '').replace('km', '').replace('KM', '').strip()
    try:
        return int(float(km_str))
    except:
        return None


def clean_year(year_str):
    """Extract year as integer"""
    if pd.isna(year_str):
        return None
    try:
        return int(year_str)
    except:
        return None


def normalize_make(make_str):
    """Normalize manufacturer name"""
    if pd.isna(make_str):
        return None
    make_str = str(make_str).strip().title()
    # Common variations
    make_map = {
        'Toyota': 'Toyota',
        'Suzuki': 'Suzuki',
        'Honda': 'Honda',
        'Daihatsu': 'Daihatsu',
        'Hyundai': 'Hyundai',
    }
    return make_map.get(make_str, make_str)


def normalize_model(model_str):
    """Normalize model name"""
    if pd.isna(model_str):
        return None
    return str(model_str).strip().title()


def normalize_fuel(fuel_str):
    """Normalize fuel type"""
    if pd.isna(fuel_str):
        return None
    fuel_str = str(fuel_str).strip().lower()
    fuel_map = {
        'petrol': 'Petrol',
        'diesel': 'Diesel',
        'cng': 'CNG',
        'hybrid': 'Hybrid',
        'electric': 'Electric',
        'ev': 'Electric',
    }
    return fuel_map.get(fuel_str, 'Petrol')  # Default to Petrol


def normalize_transmission(trans_str):
    """Normalize transmission type"""
    if pd.isna(trans_str):
        return None
    trans_str = str(trans_str).strip().lower()
    if 'auto' in trans_str or 'ags' in trans_str:
        return 'Automatic'
    return 'Manual'


def extract_features(features_str):
    """Parse features string into comma-separated list"""
    if pd.isna(features_str):
        return ''
    # Remove extra whitespace and normalize
    features = str(features_str).strip()
    return features


def parse_image_urls(urls_str):
    """Parse image URLs from string (could be JSON array or other format)"""
    if pd.isna(urls_str):
        return ''
    try:
        # Try to parse as JSON array
        urls = json.loads(str(urls_str).replace("'", '"'))
        if isinstance(urls, list):
            return json.dumps(urls)
        return urls_str
    except:
        return str(urls_str)


def compute_age(year):
    """Compute car age from year"""
    if year is None:
        return None
    current_year = datetime.now().year
    return current_year - year


def ingest_data(csv_path: str, db_path: str):
    """Main ingestion function"""
    print(f"Reading CSV from {csv_path}...")
    df = pd.read_csv(csv_path)
    
    print(f"Loaded {len(df)} records")
    print(f"Columns: {list(df.columns)}")
    
    # Clean and normalize columns
    print("\nCleaning data...")
    
    # Map CSV columns to database schema
    df_clean = pd.DataFrame()
    df_clean['ad_id'] = df['Ad ID'].astype(str)
    df_clean['car_name'] = df['Car Name'].fillna('')
    df_clean['make'] = df['Make'].apply(normalize_make)
    df_clean['model'] = df['Model'].apply(normalize_model)
    df_clean['year'] = df['Year'].apply(clean_year)
    df_clean['kms_driven'] = df["KM's driven"].apply(clean_kms)
    df_clean['price'] = df['Price'].apply(clean_price)
    df_clean['fuel_type'] = df['Fuel'].apply(normalize_fuel)
    df_clean['registration_city'] = df['Registration city'].fillna('')
    df_clean['car_documents'] = df['Car documents'].fillna('')
    df_clean['assembly'] = df['Assembly'].fillna('')
    df_clean['transmission'] = df['Transmission'].apply(normalize_transmission)
    df_clean['condition'] = df['Condition'].fillna('')
    df_clean['seller_location'] = df['Seller Location'].fillna('')
    df_clean['description'] = df['Description'].fillna('')
    df_clean['features'] = df['Car Features'].apply(extract_features)
    df_clean['image_urls'] = df["Images URL's"].apply(parse_image_urls)
    df_clean['profile_url'] = df['Car Profile'].fillna('')
    
    # Compute derived fields
    df_clean['age'] = df_clean['year'].apply(compute_age)
    
    # Remove rows with critical missing data
    print(f"\nBefore cleaning: {len(df_clean)} records")
    df_clean = df_clean.dropna(subset=['make', 'model', 'year', 'price'])
    print(f"After removing records with missing critical fields: {len(df_clean)} records")
    
    # Data quality report
    print("\n=== Data Quality Report ===")
    print(f"Total records: {len(df_clean)}")
    print(f"Price range: {df_clean['price'].min():,.0f} - {df_clean['price'].max():,.0f} PKR")
    print(f"Year range: {df_clean['year'].min():.0f} - {df_clean['year'].max():.0f}")
    print(f"Age range: {df_clean['age'].min():.0f} - {df_clean['age'].max():.0f} years")
    print(f"Mileage range: {df_clean['kms_driven'].min():,.0f} - {df_clean['kms_driven'].max():,.0f} km")
    print(f"\nMakes: {df_clean['make'].value_counts().to_dict()}")
    print(f"Fuel types: {df_clean['fuel_type'].value_counts().to_dict()}")
    print(f"Transmission: {df_clean['transmission'].value_counts().to_dict()}")
    
    # Create SQLite database
    print(f"\nCreating SQLite database at {db_path}...")
    db_dir = Path(db_path).parent
    db_dir.mkdir(parents=True, exist_ok=True)
    
    conn = sqlite3.connect(db_path)
    
    # Create table with schema
    create_table_sql = """
    CREATE TABLE IF NOT EXISTS cars (
        ad_id TEXT PRIMARY KEY,
        car_name TEXT,
        make TEXT,
        model TEXT,
        year INTEGER,
        kms_driven INTEGER,
        price REAL,
        fuel_type TEXT,
        registration_city TEXT,
        car_documents TEXT,
        assembly TEXT,
        transmission TEXT,
        condition TEXT,
        seller_location TEXT,
        description TEXT,
        features TEXT,
        image_urls TEXT,
        profile_url TEXT,
        age INTEGER
    );
    """
    
    conn.execute(create_table_sql)
    
    # Create indexes for fast searching
    print("Creating indexes...")
    indexes = [
        "CREATE INDEX IF NOT EXISTS idx_price ON cars(price);",
        "CREATE INDEX IF NOT EXISTS idx_make ON cars(make);",
        "CREATE INDEX IF NOT EXISTS idx_model ON cars(model);",
        "CREATE INDEX IF NOT EXISTS idx_year ON cars(year);",
        "CREATE INDEX IF NOT EXISTS idx_fuel ON cars(fuel_type);",
        "CREATE INDEX IF NOT EXISTS idx_transmission ON cars(transmission);",
        "CREATE INDEX IF NOT EXISTS idx_age ON cars(age);",
    ]
    
    for idx_sql in indexes:
        conn.execute(idx_sql)
    
    # Insert data
    print("Inserting data...")
    df_clean.to_sql('cars', conn, if_exists='replace', index=False)
    
    conn.commit()
    conn.close()
    
    print(f"\n✅ Successfully ingested {len(df_clean)} records into {db_path}")
    print("\nSample records:")
    print(df_clean.head(3).to_string())


if __name__ == "__main__":
    # Default paths
    csv_path = "OLX_cars_dataset00.csv"
    db_path = "data/cars.sqlite"
    
    # Check if CSV exists
    if not Path(csv_path).exists():
        print(f"❌ Error: CSV file not found at {csv_path}")
        print("Please ensure OLX_cars_dataset00.csv is in the current directory")
        exit(1)
    
    ingest_data(csv_path, db_path)
    
    # Verify
    print("\n=== Verification ===")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM cars")
    count = cursor.fetchone()[0]
    print(f"Total records in database: {count}")
    
    cursor.execute("SELECT ad_id, car_name, make, model, year, price FROM cars LIMIT 3")
    print("\nSample query results:")
    for row in cursor.fetchall():
        print(f"  {row}")
    
    conn.close()
