"""
Russian admin texts for Dental Map Bot
"""
from typing import Dict, Any


class AdminTextsRu:
    """Russian admin texts"""
    
    # Welcome messages
    WELCOME_ADMIN = "Добро пожаловать в панель администратора! 🛠️"
    WELCOME_SUPER_ADMIN = "Добро пожаловать в панель супер-администратора! 👑"
    
    # Authentication
    AUTH_REQUIRED = "Для доступа к этой функции требуется авторизация администратора."
    AUTH_SUCCESS = "Авторизация успешна! ✅"
    AUTH_FAILED = "Авторизация не удалась. Проверьте данные и попробуйте снова."
    INVALID_ADMIN_ID = "Неверный ID администратора."
    
    # Main menu
    MAIN_MENU_TITLE = "🔧 Панель администратора"
    MAIN_MENU_DESCRIPTION = "Выберите действие:"
    
    # User management
    USER_MANAGEMENT_TITLE = "👥 Управление пользователями"
    USER_LIST_TITLE = "Список пользователей"
    USER_DETAILS_TITLE = "Детали пользователя"
    USER_NOT_FOUND = "Пользователь не найден."
    USER_BLOCKED = "Пользователь заблокирован."
    USER_UNBLOCKED = "Пользователь разблокирован."
    USER_DELETED = "Пользователь удален."
    
    # Dentist management
    DENTIST_MANAGEMENT_TITLE = "🦷 Управление стоматологами"
    DENTIST_LIST_TITLE = "Список стоматологов"
    DENTIST_DETAILS_TITLE = "Детали стоматолога"
    DENTIST_NOT_FOUND = "Стоматолог не найден."
    DENTIST_APPROVED = "Стоматолог одобрен."
    DENTIST_REJECTED = "Стоматолог отклонен."
    DENTIST_SUSPENDED = "Стоматолог приостановлен."
    DENTIST_ACTIVATED = "Стоматолог активирован."
    
    # Appointment management
    APPOINTMENT_MANAGEMENT_TITLE = "📅 Управление записями"
    APPOINTMENT_LIST_TITLE = "Список записей"
    APPOINTMENT_DETAILS_TITLE = "Детали записи"
    APPOINTMENT_NOT_FOUND = "Запись не найдена."
    APPOINTMENT_CONFIRMED = "Запись подтверждена."
    APPOINTMENT_CANCELLED = "Запись отменена."
    APPOINTMENT_COMPLETED = "Запись завершена."
    
    # Statistics
    STATISTICS_TITLE = "📊 Статистика"
    STATISTICS_OVERVIEW = "Обзор статистики"
    STATISTICS_USERS = "Статистика пользователей"
    STATISTICS_DENTISTS = "Статистика стоматологов"
    STATISTICS_APPOINTMENTS = "Статистика записей"
    STATISTICS_REVENUE = "Статистика доходов"
    
    # Broadcast
    BROADCAST_TITLE = "📢 Рассылка сообщений"
    BROADCAST_SELECT_TYPE = "Выберите тип рассылки:"
    BROADCAST_ALL_USERS = "Всем пользователям"
    BROADCAST_ALL_DENTISTS = "Всем стоматологам"
    BROADCAST_ACTIVE_USERS = "Активным пользователям"
    BROADCAST_SPECIFIC_REGION = "По региону"
    BROADCAST_PREMIUM_DENTISTS = "Премиум стоматологам"
    
    BROADCAST_ENTER_MESSAGE = "Введите сообщение для рассылки:"
    BROADCAST_MESSAGE_SENT = "Сообщение отправлено успешно!"
    BROADCAST_MESSAGE_FAILED = "Ошибка при отправке сообщения."
    BROADCAST_CONFIRM = "Подтвердите отправку сообщения:"
    BROADCAST_CANCELLED = "Рассылка отменена."
    
    # Export
    EXPORT_TITLE = "📤 Экспорт данных"
    EXPORT_SELECT_TYPE = "Выберите тип экспорта:"
    EXPORT_USERS = "Экспорт пользователей"
    EXPORT_DENTISTS = "Экспорт стоматологов"
    EXPORT_APPOINTMENTS = "Экспорт записей"
    EXPORT_STATISTICS = "Экспорт статистики"
    
    EXPORT_SELECT_FORMAT = "Выберите формат экспорта:"
    EXPORT_CSV = "CSV"
    EXPORT_EXCEL = "Excel"
    EXPORT_PDF = "PDF"
    EXPORT_JSON = "JSON"
    
    EXPORT_SUCCESS = "Экспорт выполнен успешно!"
    EXPORT_FAILED = "Ошибка при экспорте данных."
    
    # Payment management
    PAYMENT_MANAGEMENT_TITLE = "💰 Управление платежами"
    PAYMENT_LIST_TITLE = "Список платежей"
    PAYMENT_DETAILS_TITLE = "Детали платежа"
    PAYMENT_NOT_FOUND = "Платеж не найден."
    PAYMENT_CONFIRMED = "Платеж подтвержден."
    PAYMENT_REJECTED = "Платеж отклонен."
    PAYMENT_REFUNDED = "Платеж возвращен."
    
    # System settings
    SYSTEM_SETTINGS_TITLE = "⚙️ Системные настройки"
    SETTINGS_UPDATED = "Настройки обновлены."
    SETTINGS_UPDATE_FAILED = "Ошибка при обновлении настроек."
    
    # Notifications
    NOTIFICATION_SENT = "Уведомление отправлено."
    NOTIFICATION_FAILED = "Ошибка при отправке уведомления."
    
    # Errors
    ERROR_OCCURRED = "Произошла ошибка. Попробуйте позже."
    ACCESS_DENIED = "Доступ запрещен."
    INVALID_INPUT = "Неверный ввод."
    OPERATION_FAILED = "Операция не удалась."
    
    # Success messages
    OPERATION_SUCCESS = "Операция выполнена успешно! ✅"
    DATA_SAVED = "Данные сохранены."
    DATA_UPDATED = "Данные обновлены."
    DATA_DELETED = "Данные удалены."
    
    # Confirmation messages
    CONFIRM_DELETE = "Вы уверены, что хотите удалить?"
    CONFIRM_BLOCK = "Вы уверены, что хотите заблокировать?"
    CONFIRM_UNBLOCK = "Вы уверены, что хотите разблокировать?"
    CONFIRM_APPROVE = "Вы уверены, что хотите одобрить?"
    CONFIRM_REJECT = "Вы уверены, что хотите отклонить?"
    
    # Navigation
    BACK_TO_MAIN = "⬅️ Назад в главное меню"
    BACK = "⬅️ Назад"
    CANCEL = "❌ Отмена"
    CONFIRM = "✅ Подтвердить"
    YES = "Да"
    NO = "Нет"
    
    # Status messages
    LOADING = "Загрузка..."
    PROCESSING = "Обработка..."
    SEARCHING = "Поиск..."
    
    # Pagination
    PAGE_INFO = "Страница {current} из {total}"
    NO_MORE_PAGES = "Больше страниц нет."
    
    # Filters
    FILTER_TITLE = "🔍 Фильтры"
    FILTER_APPLIED = "Фильтр применен."
    FILTER_CLEARED = "Фильтр очищен."
    
    # Search
    SEARCH_TITLE = "🔍 Поиск"
    SEARCH_ENTER_QUERY = "Введите поисковый запрос:"
    SEARCH_NO_RESULTS = "Результаты не найдены."
    SEARCH_RESULTS = "Найдено результатов: {count}"
    
    # Date and time
    DATE_FORMAT = "dd.mm.yyyy"
    TIME_FORMAT = "HH:MM"
    DATETIME_FORMAT = "dd.mm.yyyy HH:MM"
    
    # Numbers and formatting
    TOTAL_COUNT = "Всего: {count}"
    SELECTED_COUNT = "Выбрано: {count}"
    
    # Actions
    VIEW = "👁️ Просмотр"
    EDIT = "✏️ Редактировать"
    DELETE = "🗑️ Удалить"
    BLOCK = "🚫 Заблокировать"
    UNBLOCK = "✅ Разблокировать"
    APPROVE = "✅ Одобрить"
    REJECT = "❌ Отклонить"
    SUSPEND = "⏸️ Приостановить"
    ACTIVATE = "▶️ Активировать"
    CONFIRM_PAYMENT = "💰 Подтвердить платеж"
    REFUND_PAYMENT = "💸 Возврат платежа"
    
    # Status indicators
    STATUS_ACTIVE = "🟢 Активен"
    STATUS_INACTIVE = "🔴 Неактивен"
    STATUS_PENDING = "🟡 Ожидает"
    STATUS_APPROVED = "✅ Одобрен"
    STATUS_REJECTED = "❌ Отклонен"
    STATUS_SUSPENDED = "⏸️ Приостановлен"
    STATUS_BLOCKED = "🚫 Заблокирован"
    STATUS_CANCELLED = "❌ Отменен"
    STATUS_COMPLETED = "✅ Завершен"
    
    # User types
    USER_TYPE_REGULAR = "Обычный пользователь"
    USER_TYPE_PREMIUM = "Премиум пользователь"
    USER_TYPE_ADMIN = "Администратор"
    USER_TYPE_SUPER_ADMIN = "Супер-администратор"
    
    # Dentist types
    DENTIST_TYPE_ALL = "Все специализации"
    DENTIST_TYPE_MEN = "Стоматолог для мужчин"
    DENTIST_TYPE_WOMEN = "Стоматолог для женщин"
    DENTIST_TYPE_CHILDREN = "Детский стоматолог"
    
    # Payment statuses
    PAYMENT_STATUS_PENDING = "Ожидает оплаты"
    PAYMENT_STATUS_CONFIRMED = "Подтвержден"
    PAYMENT_STATUS_REJECTED = "Отклонен"
    PAYMENT_STATUS_REFUNDED = "Возвращен"
    
    # Appointment statuses
    APPOINTMENT_STATUS_PENDING = "Ожидает подтверждения"
    APPOINTMENT_STATUS_CONFIRMED = "Подтвержден"
    APPOINTMENT_STATUS_CANCELLED = "Отменен"
    APPOINTMENT_STATUS_COMPLETED = "Завершен"
    
    # Working hours
    WORKING_HOURS_REGULAR = "Обычный график"
    WORKING_HOURS_24_7 = "Круглосуточно"
    
    # Languages
    LANGUAGE_UZBEK = "O'zbekcha"
    LANGUAGE_RUSSIAN = "Русский"
    LANGUAGE_ENGLISH = "English"
    
    # Regions (Uzbekistan)
    REGION_TASHKENT_CITY = "Город Ташкент"
    REGION_TASHKENT_REGION = "Ташкентская область"
    REGION_ANDIJAN = "Андижанская область"
    REGION_BUKHARA = "Бухарская область"
    REGION_FERGANA = "Ферганская область"
    REGION_JIZZAKH = "Джизакская область"
    REGION_NAMANGAN = "Наманганская область"
    REGION_NAVOIY = "Навоийская область"
    REGION_KASHKADARYA = "Кашкадарьинская область"
    REGION_SAMARKAND = "Самаркандская область"
    REGION_SYRDARYA = "Сырдарьинская область"
    REGION_SURKHANDARYA = "Сурхандарьинская область"
    REGION_KHOREZM = "Хорезмская область"
    REGION_KARAKALPAKSTAN = "Республика Каракалпакстан"
    
    def get_text(self, key: str, **kwargs) -> str:
        """Get text with optional formatting"""
        text = getattr(self, key, key)
        if kwargs:
            try:
                return text.format(**kwargs)
            except (KeyError, ValueError):
                return text
        return text
    
    def get_all_texts(self) -> Dict[str, str]:
        """Get all texts as dictionary"""
        texts = {}
        for attr in dir(self):
            if not attr.startswith('_') and not callable(getattr(self, attr)):
                texts[attr] = getattr(self, attr)
        return texts
