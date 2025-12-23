from app.jobs.celery_app import celery_app
from app.core.database import SessionLocal
from app.services.import_service import ImportService
from app.services.geocoding_service import GeocodingService
from app.models import Property


@celery_app.task(bind=True)
def import_properties_task(self, file_path: str, config_dict: dict):
    """Background task to import properties"""
    from app.schemas.common import ImportConfig
    
    db = SessionLocal()
    try:
        config = ImportConfig(**config_dict)
        service = ImportService(db)
        result = service.import_properties(file_path, config)
        return result.model_dump()
    finally:
        db.close()


@celery_app.task(bind=True)
def geocode_properties_task(self, property_ids: list):
    """Background task to geocode properties"""
    db = SessionLocal()
    geocoder = GeocodingService()
    
    try:
        results = {"success": 0, "failed": 0}
        
        for prop_id in property_ids:
            property = db.query(Property).filter(Property.id == prop_id).first()
            if not property:
                continue
            
            if property.latitude and property.longitude:
                continue  # Already geocoded
            
            full_address = f"{property.address}, {property.city}, {property.state} {property.zip_code}"
            
            try:
                coords = geocoder.geocode(full_address)
                if coords:
                    property.latitude = coords["latitude"]
                    property.longitude = coords["longitude"]
                    results["success"] += 1
                else:
                    results["failed"] += 1
            except Exception:
                results["failed"] += 1
            
            # Update progress
            self.update_state(
                state="PROGRESS",
                meta={"current": results["success"] + results["failed"], "total": len(property_ids)}
            )
        
        db.commit()
        return results
    finally:
        db.close()


@celery_app.task
def update_mortgage_balances_task():
    """Periodic task to update estimated mortgage balances"""
    from datetime import date
    
    db = SessionLocal()
    try:
        from app.models import Mortgage
        
        mortgages = db.query(Mortgage).filter(
            Mortgage.is_released == False,
            Mortgage.original_amount != None
        ).all()
        
        updated = 0
        for mortgage in mortgages:
            new_balance = mortgage.calculate_remaining_balance(date.today())
            if mortgage.estimated_remaining_balance != new_balance:
                mortgage.estimated_remaining_balance = new_balance
                updated += 1
        
        db.commit()
        return {"updated": updated}
    finally:
        db.close()


@celery_app.task
def update_property_calculations_task():
    """Periodic task to update calculated property fields"""
    db = SessionLocal()
    try:
        from app.services.property_service import PropertyService
        
        properties = db.query(Property).filter(Property.is_deleted == False).all()
        
        service = PropertyService(db)
        updated = 0
        
        for property in properties:
            service.update_calculated_fields(property)
            updated += 1
        
        return {"updated": updated}
    finally:
        db.close()
