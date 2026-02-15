"""
Migration script to add enhanced property fields to the database.
Run this script to add new columns for richer property and owner data.

Supports data from: PropStream, DataTree, County Records, Tax Lists, etc.

Usage:
    cd backend
    python -m migrations.add_enhanced_fields
"""

from sqlalchemy import create_engine, text
import os
import sys

# Add parent directory to path to import app settings
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from app.core.config import settings
    DATABASE_URL = settings.DATABASE_URL
except ImportError:
    # Fallback if settings can't be imported
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://wholesale:wholesale_dev@localhost:5432/wholesale_crm")


def run_migration():
    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as conn:
        # Property table additions
        property_columns = [
            # Property details
            ("property_type_detail", "VARCHAR(100)"),
            ("unit_count", "INTEGER"),
            
            # Investment analysis
            ("arv", "BIGINT"),  # After Repair Value in cents
            ("arv_percentage", "NUMERIC(5,2)"),
            ("spread", "BIGINT"),  # ARV - Current Value in cents
            
            # Loan summary
            ("total_loan_balance", "BIGINT"),
            ("ltv_percentage", "NUMERIC(5,2)"),
            
            # Vacancy/Occupancy
            ("is_owner_occupied", "BOOLEAN DEFAULT TRUE"),
            
            # Foreclosure
            ("is_in_foreclosure", "BOOLEAN DEFAULT FALSE"),
            ("foreclosure_status", "VARCHAR(50)"),
            ("foreclosure_auction_date", "DATE"),
            ("foreclosure_recording_date", "DATE"),
            ("foreclosure_document_type", "VARCHAR(100)"),
            ("foreclosure_default_amount", "BIGINT"),
            
            # MLS/Listing
            ("is_listed", "BOOLEAN DEFAULT FALSE"),
            ("mls_status", "VARCHAR(50)"),
            ("mls_listing_date", "DATE"),
            ("mls_listing_price", "BIGINT"),
            ("mls_days_on_market", "INTEGER"),
            
            # Last sale (denormalized)
            ("last_sale_date", "DATE"),
            ("last_sale_price", "BIGINT"),
            
            # Tags
            ("tags", "JSONB DEFAULT '[]'::jsonb"),
            ("list_source", "VARCHAR(100)"),
        ]
        
        print("Adding columns to 'properties' table...")
        for col_name, col_type in property_columns:
            try:
                conn.execute(text(f"ALTER TABLE properties ADD COLUMN IF NOT EXISTS {col_name} {col_type}"))
                print(f"  ✓ Added {col_name}")
            except Exception as e:
                print(f"  - {col_name} (may already exist): {e}")
        
        # Create indexes for commonly filtered fields
        indexes = [
            ("idx_property_vacant", "properties", "is_vacant"),
            ("idx_property_foreclosure", "properties", "is_in_foreclosure"),
            ("idx_property_listed", "properties", "is_listed"),
        ]
        
        print("\nCreating indexes...")
        for idx_name, table, column in indexes:
            try:
                conn.execute(text(f"CREATE INDEX IF NOT EXISTS {idx_name} ON {table}({column})"))
                print(f"  ✓ Created {idx_name}")
            except Exception as e:
                print(f"  - {idx_name}: {e}")
        
        # Owner table additions
        owner_columns = [
            ("phones", "JSONB DEFAULT '[]'::jsonb"),
            ("emails", "JSONB DEFAULT '[]'::jsonb"),
            ("is_litigator", "BOOLEAN DEFAULT FALSE"),
            ("do_not_contact", "BOOLEAN DEFAULT FALSE"),
            ("contact_obtained", "BOOLEAN DEFAULT FALSE"),
        ]
        
        print("\nAdding columns to 'owners' table...")
        for col_name, col_type in owner_columns:
            try:
                conn.execute(text(f"ALTER TABLE owners ADD COLUMN IF NOT EXISTS {col_name} {col_type}"))
                print(f"  ✓ Added {col_name}")
            except Exception as e:
                print(f"  - {col_name} (may already exist): {e}")
        
        conn.commit()
        print("\n✅ Migration completed successfully!")


if __name__ == "__main__":
    run_migration()

