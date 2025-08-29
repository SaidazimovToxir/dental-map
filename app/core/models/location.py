"""
Location (Lokatsiya) model - O'zbekiston viloyat/tumanlar uchun
"""
from sqlalchemy import Column, String, Integer, Float, Text, Boolean
from sqlalchemy.orm import relationship
from .base import BaseModel


class Location(BaseModel):
    """Lokatsiya modeli - viloyat va tumanlar"""
    
    __tablename__ = "locations"
    
    # Lokatsiya ma'lumotlari
    name_uz = Column(
        String(100), 
        nullable=False,
        comment="O'zbek tilidagi nomi"
    )
    
    name_ru = Column(
        String(100), 
        nullable=False,
        comment="Rus tilidagi nomi"
    )
    
    # Lokatsiya turi (viloyat/tuman)
    location_type = Column(
        String(20), 
        nullable=False,
        comment="Lokatsiya turi: region yoki district"
    )
    
    # Parent lokatsiya (tuman uchun viloyat)
    parent_id = Column(
        Integer, 
        nullable=True,
        comment="Yuqori darajali lokatsiya ID (tuman uchun viloyat)"
    )
    
    # GPS koordinatalari (tuman/viloyat markazlari)
    latitude = Column(
        Float, 
        nullable=True,
        comment="GPS kenglik"
    )
    
    longitude = Column(
        Float, 
        nullable=True,
        comment="GPS uzunlik"
    )
    
    # Qo'shimcha ma'lumotlar
    code = Column(
        String(10), 
        nullable=True,
        unique=True,
        comment="Lokatsiya kodi"
    )
    
    postal_code = Column(
        String(10), 
        nullable=True,
        comment="Pochta indeksi"
    )
    
    # Prioritet (ro'yxatda ko'rsatish tartibi uchun)
    sort_order = Column(
        Integer, 
        default=0,
        comment="Saralash tartibi"
    )
    
    # Faollik
    is_popular = Column(
        Boolean, 
        default=False,
        comment="Mashhur joylar"
    )
    
    @property
    def children(self):
        """Child lokatsiyalar (viloyat uchun tumanlar)"""
        if self.location_type == "region":
            # Bu viloyatning tumanlarini qaytarish
            # Keyingi qismda relationship orqali amalga oshiriladi
            pass
    
    def get_name(self, language: str = "uz"):
        """Tilga mos nom qaytarish"""
        if language == "ru":
            return self.name_ru
        return self.name_uz
    
    def get_full_name(self, language: str = "uz"):
        """To'liq nom (viloyat + tuman)"""
        name = self.get_name(language)
        
        if self.location_type == "district" and self.parent_id:
            # Parent viloyat nomini olish kerak
            # Keyingi qismda relationship orqali amalga oshiriladi
            pass
        
        return name
    
    def __repr__(self):
        return f"<Location(id={self.id}, name='{self.name_uz}', type={self.location_type})>"


# O'zbekiston viloyat va tumanlarini dastlabki ma'lumotlari
UZBEKISTAN_LOCATIONS = [
    # Viloyatlar
    {"name_uz": "Andijon viloyati", "name_ru": "Андижанская область", "type": "region", "code": "AN"},
    {"name_uz": "Buxoro viloyati", "name_ru": "Бухарская область", "type": "region", "code": "BU"},
    {"name_uz": "Farg'ona viloyati", "name_ru": "Ферганская область", "type": "region", "code": "FA"},
    {"name_uz": "Jizzax viloyati", "name_ru": "Джизакская область", "type": "region", "code": "JI"},
    {"name_uz": "Xorazm viloyati", "name_ru": "Хорезмская область", "type": "region", "code": "XO"},
    {"name_uz": "Namangan viloyati", "name_ru": "Наманганская область", "type": "region", "code": "NA"},
    {"name_uz": "Navoiy viloyati", "name_ru": "Навоийская область", "type": "region", "code": "NV"},
    {"name_uz": "Qashqadaryo viloyati", "name_ru": "Кашкадарьинская область", "type": "region", "code": "QA"},
    {"name_uz": "Qoraqalpog'iston Respublikasi", "name_ru": "Республика Каракалпакстан", "type": "region", "code": "QR"},
    {"name_uz": "Samarqand viloyati", "name_ru": "Самаркандская область", "type": "region", "code": "SA"},
    {"name_uz": "Sirdaryo viloyati", "name_ru": "Сырдарьинская область", "type": "region", "code": "SI"},
    {"name_uz": "Surxondaryo viloyati", "name_ru": "Сурхандарьинская область", "type": "region", "code": "SU"},
    {"name_uz": "Toshkent viloyati", "name_ru": "Ташкентская область", "type": "region", "code": "TO"},
    {"name_uz": "Toshkent shahri", "name_ru": "город Ташкент", "type": "region", "code": "TK"},
    
    # Toshkent shahrining tumanlari
    {"name_uz": "Bektemir tumani", "name_ru": "Бектемирский район", "type": "district", "parent": "TK"},
    {"name_uz": "Chilonzor tumani", "name_ru": "Чиланзарский район", "type": "district", "parent": "TK"},
    {"name_uz": "Mirabad tumani", "name_ru": "Мирабадский район", "type": "district", "parent": "TK"},
    {"name_uz": "Mirobod tumani", "name_ru": "Мирободский район", "type": "district", "parent": "TK"},
    {"name_uz": "Olmazor tumani", "name_ru": "Алмазарский район", "type": "district", "parent": "TK"},
    {"name_uz": "Sergeli tumani", "name_ru": "Сергелийский район", "type": "district", "parent": "TK"},
    {"name_uz": "Shayxontohur tumani", "name_ru": "Шайхонтохурский район", "type": "district", "parent": "TK"},
    {"name_uz": "Uchtepa tumani", "name_ru": "Учтепинский район", "type": "district", "parent": "TK"},
    {"name_uz": "Yakkasaroy tumani", "name_ru": "Яккасарайский район", "type": "district", "parent": "TK"},
    {"name_uz": "Yashnobod tumani", "name_ru": "Яшнободский район", "type": "district", "parent": "TK"},
    {"name_uz": "Yunusobod tumani", "name_ru": "Юнусабадский район", "type": "district", "parent": "TK"},
    {"name_uz": "Yangulik tumani", "name_ru": "Янгиликский район", "type": "district", "parent": "TK"},
    
    # Toshkent viloyati tumanlari
    {"name_uz": "Angiren shahri", "name_ru": "город Ангрен", "type": "district", "parent": "TO"},
    {"name_uz": "Bekobod shahri", "name_ru": "город Бекабад", "type": "district", "parent": "TO"},
    {"name_uz": "Chirchiq shahri", "name_ru": "город Чирчик", "type": "district", "parent": "TO"},
    {"name_uz": "Olmaliq shahri", "name_ru": "город Алмалык", "type": "district", "parent": "TO"},
    {"name_uz": "Angren tumani", "name_ru": "Ангренский район", "type": "district", "parent": "TO"},
    {"name_uz": "Bo'stonliq tumani", "name_ru": "Бустанлыкский район", "type": "district", "parent": "TO"},
    {"name_uz": "Bo'ka tumani", "name_ru": "Букинский район", "type": "district", "parent": "TO"},
    {"name_uz": "Chinoz tumani", "name_ru": "Чиназский район", "type": "district", "parent": "TO"},
    {"name_uz": "Qibray tumani", "name_ru": "Кибрайский район", "type": "district", "parent": "TO"},
    {"name_uz": "Quyi Chirchiq tumani", "name_ru": "Нижнечирчикский район", "type": "district", "parent": "TO"},
    {"name_uz": "Oqqo'rg'on tumani", "name_ru": "Аккурганский район", "type": "district", "parent": "TO"},
    {"name_uz": "Ohangaron tumani", "name_ru": "Ахангаранский район", "type": "district", "parent": "TO"},
    {"name_uz": "Parkent tumani", "name_ru": "Паркентский район", "type": "district", "parent": "TO"},
    {"name_uz": "Piskent tumani", "name_ru": "Пскентский район", "type": "district", "parent": "TO"},
    {"name_uz": "Yuqori Chirchiq tumani", "name_ru": "Верхнечирчикский район", "type": "district", "parent": "TO"},
    {"name_uz": "Zangiota tumani", "name_ru": "Зангиатинский район", "type": "district", "parent": "TO"},
]