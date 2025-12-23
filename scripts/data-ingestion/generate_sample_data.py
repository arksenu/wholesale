#!/usr/bin/env python3
"""
Generate sample property data for testing the Wholesale Real Estate CRM.
Generates realistic Indianapolis/Marion County property data.
"""

import csv
import random
from datetime import datetime, timedelta
from faker import Faker
import os

fake = Faker()

# Indianapolis zip codes
INDIANAPOLIS_ZIPS = [
    "46201", "46202", "46203", "46204", "46205", "46206", "46208", "46214",
    "46216", "46217", "46218", "46219", "46220", "46221", "46222", "46224",
    "46225", "46226", "46227", "46228", "46229", "46231", "46234", "46235",
    "46236", "46237", "46239", "46240", "46241", "46250", "46254", "46256",
    "46259", "46260", "46268", "46278"
]

STREET_TYPES = ["St", "Ave", "Blvd", "Dr", "Ln", "Way", "Ct", "Pl", "Rd"]
STREET_NAMES = [
    "Meridian", "Pennsylvania", "Capitol", "Washington", "Market", "Ohio",
    "Michigan", "Indiana", "New York", "Vermont", "Massachusetts", "Illinois",
    "Delaware", "Alabama", "College", "Central", "Rural", "Keystone",
    "Shadeland", "Post", "Emerson", "Sherman", "Arlington", "Franklin"
]

PROPERTY_TYPES = ["sfr", "multi_family", "condo", "townhouse", "land"]
OWNER_TYPES = ["individual", "corporate", "trust"]

LLC_SUFFIXES = [" LLC", " Inc", " Corp", " LP", " Properties", " Holdings", " Investments"]
TRUST_SUFFIXES = [" Trust", " Family Trust", " Living Trust", " Revocable Trust"]

def generate_parcel_id():
    """Generate a Marion County-style parcel ID"""
    return f"{random.randint(1,99):02d}-{random.randint(1,99):02d}-{random.randint(1,99):02d}-{random.randint(100,999)}-{random.randint(100,999)}.{random.randint(0,9):03d}-{random.randint(0,9):03d}"

def generate_address():
    """Generate a realistic Indianapolis address"""
    number = random.randint(100, 9999)
    direction = random.choice(["N", "S", "E", "W", ""])
    street = random.choice(STREET_NAMES)
    street_type = random.choice(STREET_TYPES)
    
    if direction:
        return f"{number} {direction} {street} {street_type}"
    return f"{number} {street} {street_type}"

def generate_owner_name():
    """Generate owner name (individual or entity)"""
    owner_type = random.choices(
        ["individual", "corporate", "trust"],
        weights=[0.7, 0.2, 0.1]
    )[0]
    
    if owner_type == "individual":
        return fake.name(), "individual"
    elif owner_type == "corporate":
        name = fake.company() + random.choice(LLC_SUFFIXES)
        return name, "corporate"
    else:
        name = fake.last_name() + random.choice(TRUST_SUFFIXES)
        return name, "trust"

def generate_property():
    """Generate a single property record"""
    zip_code = random.choice(INDIANAPOLIS_ZIPS)
    address = generate_address()
    owner_name, owner_type = generate_owner_name()
    
    # Property characteristics
    property_type = random.choices(
        PROPERTY_TYPES,
        weights=[0.6, 0.15, 0.1, 0.1, 0.05]
    )[0]
    
    year_built = random.randint(1920, 2023)
    
    if property_type == "land":
        bedrooms = 0
        bathrooms = 0
        sqft = 0
        lot_size = random.randint(5000, 50000)
    elif property_type == "multi_family":
        bedrooms = random.randint(4, 12)
        bathrooms = random.randint(2, 6)
        sqft = random.randint(2000, 6000)
        lot_size = random.randint(4000, 20000)
    else:
        bedrooms = random.randint(2, 5)
        bathrooms = random.choice([1, 1.5, 2, 2.5, 3, 3.5])
        sqft = random.randint(800, 3500)
        lot_size = random.randint(3000, 15000)
    
    # Values (based on property characteristics and type)
    base_value = sqft * random.randint(80, 200) if sqft > 0 else lot_size * random.randint(2, 10)
    assessed_value = int(base_value * random.uniform(0.8, 1.0))
    land_value = int(assessed_value * random.uniform(0.15, 0.35))
    improvement_value = assessed_value - land_value
    market_value = int(assessed_value * random.uniform(1.0, 1.3))
    
    # Determine if absentee
    is_absentee = random.random() < 0.35
    
    if is_absentee:
        # Generate different mailing address
        if random.random() < 0.3:
            # Out of state
            mailing_state = random.choice(["FL", "TX", "CA", "AZ", "OH", "MI", "IL", "GA"])
            mailing_city = fake.city()
        else:
            mailing_state = "IN"
            mailing_city = random.choice(["Indianapolis", "Carmel", "Fishers", "Noblesville", "Greenwood"])
        mailing_address = generate_address()
        mailing_zip = fake.zipcode()
    else:
        mailing_address = address
        mailing_city = "Indianapolis"
        mailing_state = "IN"
        mailing_zip = zip_code
    
    # Sale history
    years_since_sale = random.randint(0, 30)
    sale_date = datetime.now() - timedelta(days=years_since_sale * 365 + random.randint(0, 364))
    sale_price = int(market_value * random.uniform(0.6, 1.1))
    
    # Mortgage (if not free and clear)
    is_free_clear = random.random() < 0.25
    if is_free_clear:
        mortgage_amount = 0
        mortgage_balance = 0
    else:
        mortgage_amount = int(sale_price * random.uniform(0.7, 0.95))
        # Estimate paydown based on years
        paydown_rate = 0.02 * years_since_sale  # ~2% per year rough estimate
        mortgage_balance = int(mortgage_amount * max(0.1, 1 - paydown_rate))
    
    equity = market_value - mortgage_balance
    equity_percent = (equity / market_value * 100) if market_value > 0 else 0
    
    return {
        "parcel_id": generate_parcel_id(),
        "address": address,
        "city": "Indianapolis",
        "state": "IN",
        "zip_code": zip_code,
        "county": "Marion",
        "property_type": property_type,
        "bedrooms": bedrooms,
        "bathrooms": bathrooms,
        "sqft": sqft,
        "lot_size_sqft": lot_size,
        "year_built": year_built,
        "assessed_value": assessed_value,
        "land_value": land_value,
        "improvement_value": improvement_value,
        "estimated_market_value": market_value,
        "owner_name": owner_name,
        "owner_type": owner_type,
        "mailing_address": mailing_address,
        "mailing_city": mailing_city,
        "mailing_state": mailing_state,
        "mailing_zip": mailing_zip,
        "is_absentee": is_absentee,
        "last_sale_date": sale_date.strftime("%Y-%m-%d"),
        "last_sale_price": sale_price,
        "mortgage_amount": mortgage_amount,
        "mortgage_balance": mortgage_balance,
        "equity": equity,
        "equity_percent": round(equity_percent, 1),
        "is_tax_delinquent": random.random() < 0.05,
        "has_code_violations": random.random() < 0.03,
    }

def generate_sample_csv(output_path: str, num_properties: int = 1000):
    """Generate a sample CSV file"""
    properties = [generate_property() for _ in range(num_properties)]
    
    fieldnames = list(properties[0].keys())
    
    with open(output_path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(properties)
    
    print(f"Generated {num_properties} properties to {output_path}")

if __name__ == "__main__":
    output_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(output_dir, "sample_properties.csv")
    
    generate_sample_csv(output_path, num_properties=1000)
    print("\nSample data includes:")
    print("- 1000 Indianapolis properties")
    print("- ~35% absentee owners")
    print("- ~25% free and clear")
    print("- ~5% tax delinquent")
    print("- Mix of SFR, multi-family, condo, townhouse, and land")
    print("\nTo import, upload this file through the Import page in the CRM.")
