"""
Location service for handling geographic data
"""
from typing import List, Dict, Optional, Tuple
from sqlalchemy.orm import Session
from app.core.models.location import Location
from app.core.services.base_service import BaseService
from app.core.utils.logger import get_logger

logger = get_logger(__name__)


class LocationService(BaseService):
    """Location service for geographic operations"""
    
    def __init__(self, db: Session):
        super().__init__(db, Location)
    
    def get_regions(self, language: str = "uz") -> List[Dict]:
        """
        Get all regions
        
        Args:
            language: Language code (uz, ru, en)
        
        Returns:
            List of regions with translations
        """
        try:
            regions = self.db.query(Location).filter(
                Location.type == "region",
                Location.is_active == True
            ).all()
            
            result = []
            for region in regions:
                region_data = {
                    "id": region.id,
                    "code": region.code,
                    "name": getattr(region, f"name_{language}", region.name_uz),
                    "type": region.type,
                    "parent_id": region.parent_id
                }
                result.append(region_data)
            
            return result
        except Exception as e:
            logger.error(f"Error getting regions: {e}")
            return []
    
    def get_districts_by_region(self, region_code: str, language: str = "uz") -> List[Dict]:
        """
        Get districts by region code
        
        Args:
            region_code: Region code
            language: Language code (uz, ru, en)
        
        Returns:
            List of districts in the region
        """
        try:
            # First get the region
            region = self.db.query(Location).filter(
                Location.code == region_code,
                Location.type == "region",
                Location.is_active == True
            ).first()
            
            if not region:
                return []
            
            # Get districts in this region
            districts = self.db.query(Location).filter(
                Location.parent_id == region.id,
                Location.type == "district",
                Location.is_active == True
            ).all()
            
            result = []
            for district in districts:
                district_data = {
                    "id": district.id,
                    "code": district.code,
                    "name": getattr(district, f"name_{language}", district.name_uz),
                    "type": district.type,
                    "parent_id": district.parent_id,
                    "region_code": region_code
                }
                result.append(district_data)
            
            return result
        except Exception as e:
            logger.error(f"Error getting districts by region: {e}")
            return []
    
    def get_location_info(self, region_code: str, district_code: str = None) -> Optional[Dict]:
        """
        Get location information by region and district codes
        
        Args:
            region_code: Region code
            district_code: District code (optional)
        
        Returns:
            Location information dictionary
        """
        try:
            region = self.db.query(Location).filter(
                Location.code == region_code,
                Location.type == "region",
                Location.is_active == True
            ).first()
            
            if not region:
                return None
            
            location_info = {
                "region": {
                    "id": region.id,
                    "code": region.code,
                    "name_uz": region.name_uz,
                    "name_ru": region.name_ru,
                    "name_en": region.name_en
                }
            }
            
            if district_code:
                district = self.db.query(Location).filter(
                    Location.code == district_code,
                    Location.parent_id == region.id,
                    Location.type == "district",
                    Location.is_active == True
                ).first()
                
                if district:
                    location_info["district"] = {
                        "id": district.id,
                        "code": district.code,
                        "name_uz": district.name_uz,
                        "name_ru": district.name_ru,
                        "name_en": district.name_en
                    }
            
            return location_info
        except Exception as e:
            logger.error(f"Error getting location info: {e}")
            return None

    def validate_coordinates(self, latitude: float, longitude: float) -> bool:
        """
        Validate if coordinates are within Uzbekistan
        
        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate
        
        Returns:
            True if coordinates are valid for Uzbekistan
        """
        try:
            # Uzbekistan boundaries (approximate)
            # North: 45.6° N, South: 37.2° N
            # East: 73.8° E, West: 56.0° E
            
            if not (-90 <= latitude <= 90) or not (-180 <= longitude <= 180):
                return False
            
            # Check if within Uzbekistan boundaries
            if 37.2 <= latitude <= 45.6 and 56.0 <= longitude <= 73.8:
                return True
            
            return False
        except Exception as e:
            logger.error(f"Error validating coordinates: {e}")
            return False
    
    def get_region_by_coordinates(self, latitude: float, longitude: float) -> Optional[Dict]:
        """
        Get region by coordinates (simplified implementation)
        
        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate
        
        Returns:
            Region information or None
        """
        try:
            # This is a simplified implementation
            # In a real application, you would use a geocoding service
            # or a more sophisticated coordinate-to-region mapping
            
            # For now, return a default region (Tashkent)
            default_region = self.db.query(Location).filter(
                Location.code == "TAS",
                Location.type == "region",
                Location.is_active == True
            ).first()
            
            if default_region:
                return {
                    "id": default_region.id,
                    "code": default_region.code,
                    "name_uz": default_region.name_uz,
                    "name_ru": default_region.name_ru,
                    "name_en": default_region.name_en
                }
            
            return None
        except Exception as e:
            logger.error(f"Error getting region by coordinates: {e}")
            return None
    
    def validate_coordinates(self, latitude: float, longitude: float) -> bool:
        """
        Validate coordinates
        
        Args:
            latitude: Latitude coordinate
            longitude: Longitude coordinate
        
        Returns:
            True if coordinates are valid, False otherwise
        """
        try:
            # Basic coordinate validation
            if not isinstance(latitude, (int, float)) or not isinstance(longitude, (int, float)):
                return False
            
            # Check if coordinates are within reasonable bounds for Uzbekistan
            # Uzbekistan roughly: 37.0°N to 45.6°N, 56.0°E to 73.1°E
            if not (37.0 <= latitude <= 45.6):
                return False
            
            if not (56.0 <= longitude <= 73.1):
                return False
            
            return True
        except Exception as e:
            logger.error(f"Error validating coordinates: {e}")
            return False
    
    def calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculate distance between two points using Haversine formula
        
        Args:
            lat1, lon1: First point coordinates
            lat2, lon2: Second point coordinates
        
        Returns:
            Distance in kilometers
        """
        try:
            import math
            
            # Convert to radians
            lat1_rad = math.radians(lat1)
            lon1_rad = math.radians(lon1)
            lat2_rad = math.radians(lat2)
            lon2_rad = math.radians(lon2)
            
            # Haversine formula
            dlat = lat2_rad - lat1_rad
            dlon = lon2_rad - lon1_rad
            
            a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
            c = 2 * math.asin(math.sqrt(a))
            
            # Earth's radius in kilometers
            r = 6371
            
            return c * r
        except Exception as e:
            logger.error(f"Error calculating distance: {e}")
            return 0.0
    
    def find_nearby_locations(self, latitude: float, longitude: float, radius_km: float = 10.0) -> List[Dict]:
        """
        Find locations within specified radius
        
        Args:
            latitude: Center point latitude
            longitude: Center point longitude
            radius_km: Search radius in kilometers
        
        Returns:
            List of nearby locations
        """
        try:
            # This is a simplified implementation
            # In a real application, you would use spatial queries or geocoding services
            
            # For now, return empty list
            # You could implement this by:
            # 1. Using PostGIS for spatial queries
            # 2. Using external geocoding services
            # 3. Implementing a simple distance calculation for stored locations
            
            return []
        except Exception as e:
            logger.error(f"Error finding nearby locations: {e}")
            return []
    
    def populate_default_locations(self) -> bool:
        """
        Populate database with default Uzbekistan regions and districts
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Check if data already exists
            existing_regions = self.db.query(Location).filter(
                Location.type == "region"
            ).count()
            
            if existing_regions > 0:
                logger.info("Location data already exists, skipping population")
                return True
            
            # Default Uzbekistan regions
            regions_data = [
                {"code": "TAS", "name_uz": "Toshkent shahri", "name_ru": "Город Ташкент", "name_en": "Tashkent City"},
                {"code": "TAS_REG", "name_uz": "Toshkent viloyati", "name_ru": "Ташкентская область", "name_en": "Tashkent Region"},
                {"code": "AND", "name_uz": "Andijon viloyati", "name_ru": "Андижанская область", "name_en": "Andijan Region"},
                {"code": "BUX", "name_uz": "Buxoro viloyati", "name_ru": "Бухарская область", "name_en": "Bukhara Region"},
                {"code": "FAR", "name_uz": "Farg'ona viloyati", "name_ru": "Ферганская область", "name_en": "Fergana Region"},
                {"code": "JIZ", "name_uz": "Jizzax viloyati", "name_ru": "Джизакская область", "name_en": "Jizzakh Region"},
                {"code": "NAM", "name_uz": "Namangan viloyati", "name_ru": "Наманганская область", "name_en": "Namangan Region"},
                {"code": "NAV", "name_uz": "Navoiy viloyati", "name_ru": "Навоийская область", "name_en": "Navoiy Region"},
                {"code": "QAS", "name_uz": "Qashqadaryo viloyati", "name_ru": "Кашкадарьинская область", "name_en": "Kashkadarya Region"},
                {"code": "SAM", "name_uz": "Samarqand viloyati", "name_ru": "Самаркандская область", "name_en": "Samarkand Region"},
                {"code": "SIR", "name_uz": "Sirdaryo viloyati", "name_ru": "Сырдарьинская область", "name_en": "Syrdarya Region"},
                {"code": "SUR", "name_uz": "Surxondaryo viloyati", "name_ru": "Сурхандарьинская область", "name_en": "Surkhandarya Region"},
                {"code": "XOR", "name_uz": "Xorazm viloyati", "name_ru": "Хорезмская область", "name_en": "Khorezm Region"},
                {"code": "QOR", "name_uz": "Qoraqalpog'iston Respublikasi", "name_ru": "Республика Каракалпакстан", "name_en": "Republic of Karakalpakstan"},
            ]
            
            # Create regions
            for region_data in regions_data:
                region = Location(
                    code=region_data["code"],
                    name_uz=region_data["name_uz"],
                    name_ru=region_data["name_ru"],
                    name_en=region_data["name_en"],
                    type="region",
                    is_active=True
                )
                self.db.add(region)
            
            self.db.commit()
            logger.info("Default regions populated successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error populating default locations: {e}")
            self.db.rollback()
            return False
