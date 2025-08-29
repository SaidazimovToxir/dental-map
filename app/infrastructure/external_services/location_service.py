from typing import Dict, List, Optional, Tuple
import json
from geopy.distance import geodesic
from app.core.utils.constants import UZBEKISTAN_REGIONS


class LocationService:
    # Uzbekistan regions data
    UZBEKISTAN_REGIONS = {
        'toshkent_sh': {
            'name': {'uz': 'Toshkent sh.', 'ru': 'г. Ташкент'},
            'center': [41.2995, 69.2401],
            'districts': {
                'bektemir': {'name': {'uz': 'Bektemir', 'ru': 'Бектемир'}, 'coordinates': [41.2044, 69.3367]},
                'chilonzor': {'name': {'uz': 'Chilonzor', 'ru': 'Чиланзар'}, 'coordinates': [41.2753, 69.2036]},
                'fargona': {'name': {'uz': 'Farg\'ona', 'ru': 'Фергана'}, 'coordinates': [41.3242, 69.2736]},
                'mirobod': {'name': {'uz': 'Mirobod', 'ru': 'Мирабад'}, 'coordinates': [41.2856, 69.2734]},
                'mirzo_ulugbek': {'name': {'uz': 'Mirzo Ulug\'bek', 'ru': 'Мирзо Улугбек'}, 'coordinates': [41.3145, 69.3344]},
                'olmazor': {'name': {'uz': 'Olmazor', 'ru': 'Алмазар'}, 'coordinates': [41.3342, 69.2124]},
                'sergeli': {'name': {'uz': 'Sergeli', 'ru': 'Сергели'}, 'coordinates': [41.2256, 69.2236]},
                'shayxontohur': {'name': {'uz': 'Shayxontohur', 'ru': 'Шайхантахур'}, 'coordinates': [41.3267, 69.2456]},
                'uchtepa': {'name': {'uz': 'Uchtepa', 'ru': 'Учтепа'}, 'coordinates': [41.2856, 69.1844]},
                'yakkasaroy': {'name': {'uz': 'Yakkasaroy', 'ru': 'Яккасарай'}, 'coordinates': [41.2934, 69.2267]},
                'yashnobod': {'name': {'uz': 'Yashnobod', 'ru': 'Яшнабад'}, 'coordinates': [41.2342, 69.2856]},
                'yunusobod': {'name': {'uz': 'Yunusobod', 'ru': 'Юнусабад'}, 'coordinates': [41.3567, 69.2889]}
            }
        },
        'toshkent_vil': {
            'name': {'uz': 'Toshkent vil.', 'ru': 'Ташкентская обл.'},
            'center': [41.0, 69.0],
            'districts': {
                'angren': {'name': {'uz': 'Angren', 'ru': 'Ангрен'}, 'coordinates': [41.0167, 70.1436]},
                'bekobod': {'name': {'uz': 'Bekobod', 'ru': 'Бекабад'}, 'coordinates': [40.2167, 69.2667]},
                'chinoz': {'name': {'uz': 'Chinoz', 'ru': 'Чиназ'}, 'coordinates': [40.9333, 68.7833]},
                'qibray': {'name': {'uz': 'Qibray', 'ru': 'Кибрай'}, 'coordinates': [41.3833, 69.4667]},
                'nukus': {'name': {'uz': 'Nukus', 'ru': 'Нукус'}, 'coordinates': [40.5167, 69.25]},
                'ohangaron': {'name': {'uz': 'Ohangaron', 'ru': 'Ахангаран'}, 'coordinates': [40.9167, 70.1167]},
                'oqqorgon': {'name': {'uz': 'Oqqo\'rg\'on', 'ru': 'Аккурган'}, 'coordinates': [40.8, 68.8667]},
                'piskent': {'name': {'uz': 'Piskent', 'ru': 'Пскент'}, 'coordinates': [41.0333, 68.7833]},
                'quyichirchiq': {'name': {'uz': 'Quyichirchiq', 'ru': 'Куйичирчик'}, 'coordinates': [41.4833, 70.1]},
                'toshkent': {'name': {'uz': 'Toshkent', 'ru': 'Ташкент'}, 'coordinates': [41.3, 69.2667]},
                'yangiyo\'l': {'name': {'uz': 'Yangiyo\'l', 'ru': 'Янгиюль'}, 'coordinates': [41.1167, 69.0667]},
                'yuqorichirchiq': {'name': {'uz': 'Yuqorichirchiq', 'ru': 'Юкоричирчик'}, 'coordinates': [41.5833, 70.4667]}
            }
        },
        'samarqand': {
            'name': {'uz': 'Samarqand', 'ru': 'Самарканд'},
            'center': [39.6547, 66.9597],
            'districts': {
                'bulung\'ur': {'name': {'uz': 'Bulung\'ur', 'ru': 'Булунгур'}, 'coordinates': [39.7667, 67.2667]},
                'ishtixon': {'name': {'uz': 'Ishtixon', 'ru': 'Иштыхан'}, 'coordinates': [39.9167, 66.9]},
                'jomboy': {'name': {'uz': 'Jomboy', 'ru': 'Джамбай'}, 'coordinates': [39.7167, 67.0833]},
                'kattaqorgon': {'name': {'uz': 'Kattaqo\'rg\'on', 'ru': 'Каттакурган'}, 'coordinates': [39.9, 66.2667]},
                'narpay': {'name': {'uz': 'Narpay', 'ru': 'Нарпай'}, 'coordinates': [39.5833, 66.8]},
                'nurobod': {'name': {'uz': 'Nurobod', 'ru': 'Нурабад'}, 'coordinates': [39.9833, 65.7]},
                'oqdaryo': {'name': {'uz': 'Oqdaryo', 'ru': 'Акдарья'}, 'coordinates': [40.0833, 66.8333]},
                'paxtachi': {'name': {'uz': 'Paxtachi', 'ru': 'Пахтачи'}, 'coordinates': [39.3667, 66.7833]},
                'payariq': {'name': {'uz': 'Payariq', 'ru': 'Пайарык'}, 'coordinates': [39.4667, 67.3167]},
                'qoshrabot': {'name': {'uz': 'Qo\'shrabot', 'ru': 'Кошработ'}, 'coordinates': [39.5, 66.4333]},
                'samarqand': {'name': {'uz': 'Samarqand', 'ru': 'Самарканд'}, 'coordinates': [39.6547, 66.9597]},
                'toyloq': {'name': {'uz': 'Toyloq', 'ru': 'Тайлак'}, 'coordinates': [39.5333, 67.0167]},
                'urgut': {'name': {'uz': 'Urgut', 'ru': 'Ургут'}, 'coordinates': [39.4, 67.2333]}
            }
        },
        'buxoro': {
            'name': {'uz': 'Buxoro', 'ru': 'Бухара'},
            'center': [39.7747, 64.4286],
            'districts': {
                'buxoro': {'name': {'uz': 'Buxoro', 'ru': 'Бухара'}, 'coordinates': [39.7747, 64.4286]},
                'gijduvon': {'name': {'uz': 'G\'ijduvon', 'ru': 'Гиждуван'}, 'coordinates': [40.1, 64.6833]},
                'jondor': {'name': {'uz': 'Jondor', 'ru': 'Жондор'}, 'coordinates': [39.3, 63.7]},
                'kogon': {'name': {'uz': 'Kogon', 'ru': 'Каган'}, 'coordinates': [39.7167, 64.5667]},
                'olot': {'name': {'uz': 'Olot', 'ru': 'Алат'}, 'coordinates': [40.3833, 64.6]},
                'peshku': {'name': {'uz': 'Peshku', 'ru': 'Пешкy'}, 'coordinates': [39.9167, 63.7833]},
                'qorako\'l': {'name': {'uz': 'Qorako\'l', 'ru': 'Каракуль'}, 'coordinates': [39.5333, 63.8333]},
                'qoravulbozor': {'name': {'uz': 'Qoravulbozor', 'ru': 'Караулбазар'}, 'coordinates': [39.2833, 64.7167]},
                'romitan': {'name': {'uz': 'Romitan', 'ru': 'Ромитан'}, 'coordinates': [39.95, 64.3833]},
                'shofirkon': {'name': {'uz': 'Shofirkon', 'ru': 'Шафиркан'}, 'coordinates': [39.8333, 64.5167]},
                'vobkent': {'name': {'uz': 'Vobkent', 'ru': 'Вабкент'}, 'coordinates': [40.0667, 64.5167]}
            }
        }
        # Bu yerda boshqa viloyatlar ham bo'lishi kerak, lekin qisqartirish uchun faqat asosiylarini qo'shdik
}
    def __init__(self):
        self.regions_data = UZBEKISTAN_REGIONS

    def get_regions_list(self, language: str = 'uz') -> List[Dict[str, str]]:
        """Get list of all regions"""
        regions = []
        for region_code, region_data in self.regions_data.items():
            regions.append({
                'code': region_code,
                'name': region_data['name'][language],
                'center': region_data['center']
            })
        return regions

    def get_districts_by_region(self, region_code: str, language: str = 'uz') -> List[Dict[str, str]]:
        """Get districts for specific region"""
        if region_code not in self.regions_data:
            return []
        
        districts = []
        region_districts = self.regions_data[region_code]['districts']
        
        for district_code, district_data in region_districts.items():
            districts.append({
                'code': district_code,
                'name': district_data['name'][language],
                'coordinates': district_data.get('coordinates')
            })
        
        return sorted(districts, key=lambda x: x['name'])

    def get_region_by_coordinates(self, latitude: float, longitude: float) -> Optional[Dict[str, str]]:
        """Get region and district by GPS coordinates"""
        user_location = (latitude, longitude)
        closest_region = None
        closest_district = None
        min_distance = float('inf')
        
        for region_code, region_data in self.regions_data.items():
            # Check region center
            region_center = region_data['center']
            if region_center:
                distance = geodesic(user_location, region_center).kilometers
                if distance < min_distance:
                    min_distance = distance
                    closest_region = {
                        'code': region_code,
                        'name': region_data['name']['uz'],
                        'distance': distance
                    }
            
            # Check districts
            for district_code, district_data in region_data['districts'].items():
                district_coords = district_data.get('coordinates')
                if district_coords:
                    distance = geodesic(user_location, district_coords).kilometers
                    if distance < min_distance:
                        min_distance = distance
                        closest_region = {
                            'code': region_code,
                            'name': region_data['name']['uz']
                        }
                        closest_district = {
                            'code': district_code,
                            'name': district_data['name']['uz']
                        }
        
        if closest_region:
            result = {
                'region': closest_region['name'],
                'region_code': closest_region['code']
            }
            if closest_district:
                result['district'] = closest_district['name']
                result['district_code'] = closest_district['code']
            
            return result
        
        return None

    def get_location_info(self, region_code: str, district_code: str) -> Optional[Dict]:
        """Get location info by codes"""
        if region_code not in self.regions_data:
            return None
        
        region_data = self.regions_data[region_code]
        
        if district_code not in region_data['districts']:
            return None
        
        district_data = region_data['districts'][district_code]
        
        return {
            'region': region_data['name']['uz'],
            'region_code': region_code,
            'district': district_data['name']['uz'],
            'district_code': district_code,
            'coordinates': district_data.get('coordinates'),
            'latitude': district_data.get('coordinates', [0, 0])[0],
            'longitude': district_data.get('coordinates', [0, 0])[1]
        }

    def calculate_distance(self, point1: Tuple[float, float], point2: Tuple[float, float]) -> float:
        """Calculate distance between two points in kilometers"""
        return geodesic(point1, point2).kilometers

    def get_nearby_locations(self, latitude: float, longitude: float, 
                           radius_km: float = 50) -> List[Dict]:
        """Get locations within radius"""
        user_location = (latitude, longitude)
        nearby_locations = []
        
        for region_code, region_data in self.regions_data.items():
            for district_code, district_data in region_data['districts'].items():
                district_coords = district_data.get('coordinates')
                if district_coords:
                    distance = geodesic(user_location, district_coords).kilometers
                    if distance <= radius_km:
                        nearby_locations.append({
                            'region': region_data['name']['uz'],
                            'region_code': region_code,
                            'district': district_data['name']['uz'],
                            'district_code': district_code,
                            'distance': round(distance, 2),
                            'coordinates': district_coords
                        })
        
        return sorted(nearby_locations, key=lambda x: x['distance'])

    def validate_coordinates(self, latitude: float, longitude: float) -> bool:
        """Validate if coordinates are within Uzbekistan bounds"""
        # Uzbekistan approximate bounds
        uzbekistan_bounds = {
            'min_lat': 37.0,
            'max_lat': 45.6,
            'min_lon': 55.9,
            'max_lon': 73.2
        }
        
        return (uzbekistan_bounds['min_lat'] <= latitude <= uzbekistan_bounds['max_lat'] and
                uzbekistan_bounds['min_lon'] <= longitude <= uzbekistan_bounds['max_lon'])

    def get_region_center(self, region_code: str) -> Optional[Tuple[float, float]]:
        """Get center coordinates of region"""
        if region_code in self.regions_data:
            center = self.regions_data[region_code]['center']
            return tuple(center) if center else None
        return None

    def get_popular_locations(self, limit: int = 10) -> List[Dict]:
        """Get most popular locations (major cities)"""
        popular_cities = [
            'toshkent_sh_chilonzor',
            'toshkent_sh_yunusobod', 
            'samarqand_samarqand',
            'buxoro_buxoro',
            'andijon_andijon',
            'fargona_fargona',
            'namangan_namangan'
        ]
        
        locations = []
        for location in popular_cities[:limit]:
            parts = location.split('_')
            if len(parts) >= 2:
                region_code = f"{parts[0]}_{parts[1]}"
                district_code = parts[2] if len(parts) > 2 else parts[1]
                
                location_info = self.get_location_info(region_code, district_code)
                if location_info:
                    locations.append(location_info)
        
        return locations