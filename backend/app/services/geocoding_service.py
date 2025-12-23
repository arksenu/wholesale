import httpx
import time
from typing import Optional, Dict
from functools import lru_cache


class GeocodingService:
    """Geocoding service using free providers (Nominatim/Census)"""
    
    def __init__(self, provider: str = "nominatim"):
        self.provider = provider
        self.last_request_time = 0
        self.min_delay = 1.0  # Nominatim requires 1 request per second
    
    def geocode(self, address: str) -> Optional[Dict[str, float]]:
        """
        Geocode an address to lat/lng coordinates.
        Returns {"latitude": float, "longitude": float} or None if not found.
        """
        if self.provider == "census":
            return self._geocode_census(address)
        return self._geocode_nominatim(address)
    
    def _rate_limit(self):
        """Ensure we don't exceed rate limits"""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.min_delay:
            time.sleep(self.min_delay - elapsed)
        self.last_request_time = time.time()
    
    def _geocode_nominatim(self, address: str) -> Optional[Dict[str, float]]:
        """Use OpenStreetMap Nominatim for geocoding"""
        self._rate_limit()
        
        try:
            with httpx.Client() as client:
                response = client.get(
                    "https://nominatim.openstreetmap.org/search",
                    params={
                        "q": address,
                        "format": "json",
                        "limit": 1,
                        "countrycodes": "us",
                    },
                    headers={
                        "User-Agent": "WholesaleRealEstateCRM/1.0"
                    },
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    if data:
                        return {
                            "latitude": float(data[0]["lat"]),
                            "longitude": float(data[0]["lon"])
                        }
        except Exception as e:
            print(f"Nominatim geocoding error: {e}")
        
        return None
    
    def _geocode_census(self, address: str) -> Optional[Dict[str, float]]:
        """Use US Census Bureau geocoder"""
        try:
            with httpx.Client() as client:
                response = client.get(
                    "https://geocoding.geo.census.gov/geocoder/locations/onelineaddress",
                    params={
                        "address": address,
                        "benchmark": "Public_AR_Current",
                        "format": "json",
                    },
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    matches = data.get("result", {}).get("addressMatches", [])
                    if matches:
                        coords = matches[0].get("coordinates", {})
                        return {
                            "latitude": coords.get("y"),
                            "longitude": coords.get("x")
                        }
        except Exception as e:
            print(f"Census geocoding error: {e}")
        
        return None
    
    def reverse_geocode(self, latitude: float, longitude: float) -> Optional[Dict[str, str]]:
        """Reverse geocode coordinates to address"""
        self._rate_limit()
        
        try:
            with httpx.Client() as client:
                response = client.get(
                    "https://nominatim.openstreetmap.org/reverse",
                    params={
                        "lat": latitude,
                        "lon": longitude,
                        "format": "json",
                    },
                    headers={
                        "User-Agent": "WholesaleRealEstateCRM/1.0"
                    },
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    address = data.get("address", {})
                    return {
                        "address": data.get("display_name"),
                        "city": address.get("city") or address.get("town") or address.get("village"),
                        "state": address.get("state"),
                        "zip_code": address.get("postcode"),
                    }
        except Exception as e:
            print(f"Reverse geocoding error: {e}")
        
        return None
