## Bot Structure

dental_map/
├── .env.example✅                    # Environment variables namunasi
├── .gitignore✅
├── requirements.txt✅               # Python dependencies
├── docker-compose.yml✅            # Local development uchun
├── Dockerfile✅
├── README.md✅
├── main.py✅                       # Bot ishga tushirish nuqtasi
│
├── alembic/                      # Database migrations
│   ├── versions/
│   ├── env.py
│   └── alembic.ini
│
├── app/
│   ├── __init__.py
│   │
│   ├── config/
│   │   ├── __init__.py
│   │   ├── settings.py ✅          # Barcha sozlamalar
│   │   ├── database.py ✅          # Database connection
│   │   └── bot_config.py✅         # Bot konfiguratsiya
│   │
│   ├── core/
│   │   ├── __init__.py✅
│   │   │
│   │   ├── models/               # SQLAlchemy models
│   │   │   ├── __init__.py✅
│   │   │   ├── base.py✅           # Base model class
│   │   │   ├── user.py✅           # Mijoz modeli
│   │   │   ├── dentist.py✅        # Stomatolog modeli
│   │   │   ├── appointment.py✅    # Qabul modeli
│   │   │   ├── review.py✅         # Sharh/baho modeli
│   │   │   ├── admin.py✅          # Admin modeli
│   │   │   ├── payment.py✅        # To'lov modeli
│   │   │   ├── notification.py✅   # Bildirishnoma modeli
│   │   │   └── location.py✅       # Lokatsiya modeli
│   │   │
│   │   ├── services/             # Business logic
│   │   │   ├── __init__.py✅
│   │   │   ├── base_service.py✅   # Base service class
│   │   │   ├── user_service.py✅   # Mijoz xizmatlari
│   │   │   ├── dentist_service.py✅ # Stomatolog xizmatlari
│   │   │   ├── appointment_service.py✅ # Qabul xizmatlari
│   │   │   ├── review_service.py✅ # Sharh/baho xizmatlari
│   │   │   ├── admin_service.py✅  # Admin xizmatlari
│   │   │   ├── payment_service.py✅ # To'lov xizmatlari
│   │   │   ├── location_service.py # Lokatsiya xizmatlari
│   │   │   ├── notification_service.py✅ # Bildirishnoma xizmatlari
│   │   │   └── auth_service.py   # Autentifikatsiya xizmatlari
│   │   │
│   │   ├── repositories/         # Database operations
│   │   │   ├── __init__.py✅
│   │   │   ├── base_repository.py✅ # Base repository class
│   │   │   ├── user_repository.py✅
│   │   │   ├── dentist_repository.py✅
│   │   │   ├── appointment_repository.py✅
│   │   │   ├── review_repository.py✅
│   │   │   ├── admin_repository.py✅
│   │   │   ├── payment_repository.py✅
│   │   │   └── notification_repository.py✅
│   │   │
│   │   ├── schemas/              # Pydantic schemas (data validation)
│   │   │   ├── __init__.py
│   │   │   ├── user.py
│   │   │   ├── dentist.py
│   │   │   ├── appointment.py
│   │   │   ├── review.py
│   │   │   ├── admin.py
│   │   │   ├── payment.py
│   │   │   └── base.py✅
│   │   │
│   │   └── utils/                # Utility functions
│   │       ├── __init__.py✅
│   │       ├── decorators.py     # Custom decorators
│   │       ├── exceptions.py✅     # Custom exceptions
│   │       ├── validators.py✅     # Data validators
│   │       ├── helpers.py✅        # Helper functions
│   │       ├── constants.py✅      # Constants
│   │       ├── enums.py✅         # Enums
│   │       └── logger.py✅        # Logging configuration
│   │
│   ├── presentation/             # Telegram bot interface qismi
│   │   ├── __init__.py
│   │   │
│   │   ├── handlers/            # Bot handlers
│   │   │   ├── __init__.py
│   │   │   ├── base_handler.py✅  # Base handler class
│   │   │   │
│   │   │   ├── user/            # Mijoz handlers
│   │   │   │   ├── __init__.py
│   │   │   │   ├── start_handler.py✅       # /start command
│   │   │   │   ├── registration_handler.py # Ro'yxatdan o'tish
│   │   │   │   ├── dentist_search_handler.py✅(chala) # Stomatolog qidirish
│   │   │   │   ├── appointment_handler.py✅  # Qabul booking
│   │   │   │   ├── profile_handler.py     # Profil boshqaruvi
│   │   │   │   ├── review_handler.py✅      # Sharh/baho
│   │   │   │   └── settings_handler.py    # Sozlamalar
│   │   │   │
│   │   │   ├── dentist/         # Stomatolog handlers
│   │   │   │   ├── __init__.py
│   │   │   │   ├── registration_handler.py✅ # Stomatolog ro'yxati
│   │   │   │   ├── profile_handler.py✅(Chala)     # Profil boshqaruvi
│   │   │   │   ├── schedule_handler.py✅    # Jadval boshqaruvi
│   │   │   │   ├── appointment_handler.py✅ # Qabullarni boshqarish
│   │   │   │   ├── statistics_handler.py  # Statistika
│   │   │   │   └── payment_handler.py     # To'lovlar
│   │   │   │
│   │   │   └── admin/           # Admin handlers
│   │   │       ├── __init__.py
│   │   │       ├── auth_handler.py✅        # Admin autentifikatsiya
│   │   │       ├── user_management_handler.py✅ # Mijozlarni boshqarish
│   │   │       ├── dentist_management_handler.py✅ # Stomatologlarni boshqarish
│   │   │       ├── appointment_management_handler.py # Qabullarni boshqarish
│   │   │       ├── payment_management_handler.py # To'lovlarni boshqarish
│   │   │       ├── statistics_handler.py  # Statistika
│   │   │       ├── broadcast_handler.py   # Xabar tarqatish
│   │   │       └── export_handler.py      # Ma'lumot eksport
│   │   │
│   │   ├── keyboards/           # Telegram keyboards
│   │   │   ├── __init__.py
│   │   │   ├── base_keyboard.py # Base keyboard class
│   │   │   │
│   │   │   ├── user/            # Mijoz keyboards
│   │   │   │   ├── __init__.py
│   │   │   │   ├── main_keyboard.py✅       # Asosiy menu
│   │   │   │   ├── language_keyboard.py✅   # Til tanlash
│   │   │   │   ├── location_keyboard.py   # Lokatsiya
│   │   │   │   ├── dentist_keyboard.py    # Stomatolog tanlash
│   │   │   │   ├── appointment_keyboard.py # Qabul booking
│   │   │   │   ├── profile_keyboard.py    # Profil
│   │   │   │   └── review_keyboard.py     # Sharh/baho
│   │   │   │
│   │   │   ├── dentist/         # Stomatolog keyboards
│   │   │   │   ├── __init__.py
│   │   │   │   ├── main_keyboard.py       # Asosiy menu
│   │   │   │   ├── profile_keyboard.py    # Profil
│   │   │   │   ├── schedule_keyboard.py   # Jadval
│   │   │   │   └── appointment_keyboard.py # Qabullar
│   │   │   │
│   │   │   └── admin/           # Admin keyboards
│   │   │       ├── __init__.py
│   │   │       ├── main_keyboard.py✅       # Asosiy admin menu
│   │   │       ├── management_keyboard.py # Boshqaruv
│   │   │       ├── statistics_keyboard.py # Statistika
│   │   │       └── settings_keyboard.py   # Sozlamalar
│   │   │
│   │   ├── texts/               # Barcha matnlar (multi-language)
│   │   │   ├── __init__.py
│   │   │   ├── base_text.py     # Base text class
│   │   │   │
│   │   │   ├── uzbek/           # O'zbek tili matnlari
│   │   │   │   ├── __init__.py
│   │   │   │   ├── user_texts.py          # Mijoz uchun matnlar
│   │   │   │   ├── dentist_texts.py       # Stomatolog uchun matnlar
│   │   │   │   ├── admin_texts.py         # Admin uchun matnlar
│   │   │   │   ├── common_texts.py        # Umumiy matnlar
│   │   │   │   ├── error_texts.py         # Xato xabarlari
│   │   │   │   └── success_texts.py       # Muvaffaqiyat xabarlari
│   │   │   │
│   │   │   └── russian/         # Rus tili matnlari
│   │   │       ├── __init__.py
│   │   │       ├── user_texts.py
│   │   │       ├── dentist_texts.py
│   │   │       ├── admin_texts.py
│   │   │       ├── common_texts.py
│   │   │       ├── error_texts.py
│   │   │       └── success_texts.py
│   │   │
│   │   ├── middlewares/         # Bot middlewares
│   │   │   ├── __init__.py
│   │   │   ├── auth_middleware.py✅         # Autentifikatsiya
│   │   │   ├── language_middleware.py     # Til middleware
│   │   │   ├── logging_middleware.py ✅     # Logging
│   │   │   ├── rate_limit_middleware.py ✅  # Rate limiting
│   │   │   └── admin_middleware.py        # Admin huquqlarini tekshirish
│   │   │
│   │   └── states/              # FSM states
│   │       ├── __init__.py
│   │       ├── user_states.py             # Mijoz states
│   │       ├── dentist_states.py          # Stomatolog states
│   │       └── admin_states.py            # Admin states
│   │
│   └── infrastructure/          # Tashqi xizmatlar va infra
│       ├── __init__.py✅
│       │
│       ├── database/            # Database configuration
│       │   ├── __init__.py
│       │   ├── connection.py    # Database connection
│       │   └── session.py       # Database session management
│       │
│       ├── external_services/   # Tashqi API'lar
│       │   ├── __init__.py
│       │   ├── payment_gateway.py✅         # Click, Payme, Chek integration
│       │   ├── location_service.py ✅       # Geo location service
│       │   └── file_storage.py            # Fayl saqlash (rasmlar uchun)
│       │
│       ├── notifications/       # Bildirishnomalar tizimi
│       │   ├── __init__.py
│       │   ├── scheduler.py✅     # APScheduler configuration
│       │   ├── reminder_jobs.py # Eslatma job'lari
│       │   └── notification_sender.py✅     # Bildirishnoma yuboruvchi
│       │
│       └── cache/              # Kesh tizimi
│           ├── __init__.py
│           ├── redis_client.py✅  # Redis client
│           └── cache_service.py✅ # Kesh xizmatlari
│
├── scripts/                    # Utility scripts
│   ├── __init__.py
│   ├── init_db.py             # Database initialization
│   ├── create_admin.py        # Admin yaratish
│   └── backup_db.py           # Database backup
│
└── logs/                      # Log fayllari
    ├── bot.log
    ├── error.log
    └── access.log