from app.core.utils.constants import Emojis

class UserTextsRu:
    def get_welcome_message(self, user_name: str) -> str:
        return f"""🦷 Добро пожаловать в <b>Dental Map Bot</b>, {user_name}!

{Emojis.SEARCH} <b>Поиск стоматолога</b> - Найдите стоматологов рядом
{Emojis.APPOINTMENT} <b>Мои записи</b> - Управляйте своими записями
{Emojis.PROFILE} <b>Профиль</b> - Ваша личная информация
{Emojis.SETTINGS} <b>Настройки</b> - Изменить настройки бота

Выберите одну из кнопок ниже:"""

    def get_name_request_message(self) -> str:
        return f"""{Emojis.PROFILE} <b>Введите ваше имя</b>

Пожалуйста, введите ваше полное имя. Эта информация нужна для записи на прием и связи со стоматологами."""

    def get_invalid_name_message(self) -> str:
        return f"""{Emojis.ERROR} <b>Неверное имя</b>

Пожалуйста, введите правильное имя (минимум 2 символа)."""

    def get_phone_request_message(self) -> str:
        return f"""{Emojis.PHONE} <b>Предоставьте номер телефона</b>

Для записи на прием и связи со стоматологами нужен ваш номер телефона.

Нажмите кнопку ниже, чтобы поделиться номером:"""

    def get_invalid_phone_message(self) -> str:
        return f"""{Emojis.ERROR} <b>Неверный номер телефона</b>

Пожалуйста, введите номер в правильном формате или нажмите кнопку "Поделиться номером"."""

    def get_location_request_message(self) -> str:
        return f"""{Emojis.LOCATION} <b>Укажите ваше местоположение</b>

Для поиска стоматологов рядом нужна ваша локация.

Поделитесь GPS-локацией или выберите вручную:"""

    def get_region_selection_message(self) -> str:
        return f"""{Emojis.LOCATION} <b>Выберите область</b>

Выберите область, где вы проживаете:"""

    def get_district_selection_message(self) -> str:
        return f"""{Emojis.LOCATION} <b>Выберите район</b>

Выберите район, где вы проживаете:"""

    def get_registration_complete_message(self) -> str:
        return f"""{Emojis.SUCCESS} <b>Регистрация успешно завершена!</b>

Теперь вы можете использовать все возможности бота:

{Emojis.SEARCH} Искать стоматологов рядом
{Emojis.APPOINTMENT} Записываться на прием
{Emojis.REVIEW} Оставлять отзывы о стоматологах

Нажмите "Поиск стоматолога" для начала."""

    def get_dentist_search_message(self) -> str:
        return f"""{Emojis.SEARCH} <b>Поиск стоматолога</b>

Какого стоматолога ищете?"""

    def get_no_dentists_found_message(self) -> str:
        return f"""{Emojis.NOT_FOUND} <b>Стоматологи не найдены</b>

К сожалению, по вашим параметрам поиска стоматологи не найдены.

Попробуйте изменить параметры поиска."""

    def get_appointment_book_message(self, dentist_name: str) -> str:
        return f"""{Emojis.APPOINTMENT} <b>Запись на прием</b>

<b>Стоматолог:</b> Dr. {dentist_name}

Заполните данные для записи на прием:"""

    def get_appointment_success_message(self, dentist_name: str, date_time: str) -> str:
        return f"""{Emojis.SUCCESS} <b>Вы успешно записались на прием!</b>

<b>Стоматолог:</b> Dr. {dentist_name}
<b>Дата и время:</b> {date_time}

{Emojis.PENDING} Ожидайте подтверждения записи. После подтверждения вам придет уведомление.

{Emojis.INFO} За 24 часа и 1 час до приема вам придут напоминания."""

    def get_appointment_confirmed_message(self, dentist_name: str, date_time: str, address: str) -> str:
        return f"""{Emojis.CONFIRMED} <b>Ваша запись подтверждена!</b>

<b>Стоматолог:</b> Dr. {dentist_name}
<b>Дата и время:</b> {date_time}
<b>Адрес:</b> {address}

{Emojis.INFO} Приходите в назначенное время."""

    def get_appointment_cancelled_message(self, reason: str = None) -> str:
        message = f"{Emojis.CANCELLED} <b>Ваша запись отменена</b>"
        if reason:
            message += f"\n\n<b>Причина:</b> {reason}"
        message += "\n\nДля записи на другое время проведите новый поиск."
        return message

    def get_appointment_reminder_24h_message(self, dentist_name: str, date_time: str) -> str:
        return f"""{Emojis.INFO} <b>Напоминание о приеме</b>

Ваш прием у Dr. {dentist_name} завтра в {date_time}.

{Emojis.WARNING} Если не сможете прийти, заранее сообщите об этом."""

    def get_appointment_reminder_1h_message(self, dentist_name: str) -> str:
        return f"""{Emojis.INFO} <b>Напоминание о приеме</b>

Ваш прием у Dr. {dentist_name} начнется через 1 час.

{Emojis.LOCATION} Не забудьте выйти в дорогу!"""

    def get_my_appointments_message(self) -> str:
        return f"""{Emojis.APPOINTMENT} <b>Мои записи</b>

Список всех ваших записей:"""

    def get_no_appointments_message(self) -> str:
        return f"""{Emojis.INFO} <b>Записей нет</b>

У вас пока нет записей на прием.

Нажмите "Поиск стоматолога" для записи."""

    def get_review_request_message(self, dentist_name: str) -> str:
        return f"""{Emojis.REVIEW} <b>Оставьте отзыв</b>

Поделитесь мнением о Dr. {dentist_name}.

Оцените качество услуг (1-5 звезд):"""

    def get_review_success_message(self) -> str:
        return f"""{Emojis.SUCCESS} <b>Ваш отзыв принят!</b>

Ваше мнение поможет другим пользователям.

Спасибо!"""

    def get_profile_message(self, name: str, phone: str, location: str) -> str:
        return f"""{Emojis.PROFILE} <b>Мой профиль</b>

<b>Имя:</b> {name}
<b>Телефон:</b> {phone}
<b>Местоположение:</b> {location}

Используйте кнопки ниже для редактирования профиля:"""

    def get_settings_message(self, language: str) -> str:
        lang_text = "O'zbekcha" if language == 'uz' else "Русский"
        return f"""{Emojis.SETTINGS} <b>Настройки</b>

<b>Язык:</b> {lang_text}

Используйте кнопки ниже для изменения настроек:"""

    def get_help_message(self) -> str:
        return f"""{Emojis.HELP} <b>Помощь</b>

<b>Как работает бот?</b>

1️⃣ <b>Поиск стоматолога</b>
   - Поиск ближайших стоматологов по вашей локации
   - Фильтрация по специализации
   - Поиск по времени работы

2️⃣ <b>Запись на прием</b>
   - Просмотр свободного времени
   - Заполнение личных данных
   - Ожидание подтверждения

3️⃣ <b>Управление записями</b>
   - Просмотр активных записей
   - Отмена записи
   - Получение напоминаний

4️⃣ <b>Отзывы</b>
   - Оценка стоматолога
   - Описание опыта

{Emojis.PHONE} <b>Поддержка:</b> @support_username"""

    def get_error_message(self) -> str:
        return f"{Emojis.ERROR} Произошла ошибка. Попробуйте еще раз."

    def get_success_message(self) -> str:
        return f"{Emojis.SUCCESS} Успешно выполнено!"

    def get_cancelled_message(self) -> str:
        return f"{Emojis.CANCELLED} Процесс отменен."

    def get_invalid_input_message(self) -> str:
        return f"{Emojis.WARNING} Введены неверные данные. Попробуйте еще раз."

    def get_access_denied_message(self) -> str:
        return f"{Emojis.ERROR} Доступ запрещен."

    def get_maintenance_message(self) -> str:
        return f"""{Emojis.WARNING} <b>Технические работы</b>

В данный момент проводятся технические работы.

Попробуйте позже."""

    def get_support_contact_message(self) -> str:
        return f"""📞 <b>Служба поддержки</b>

Если у вас есть вопросы или обращения, вы можете связаться с нами следующими способами:

📞 <b>Телефон:</b> +998 90 123 45 67  
✉️ <b>Email:</b> support@dentalmap.uz  
💬 <b>Telegram:</b> @dentalmap_support  

🕐 <b>Время работы:</b> 09:00 - 18:00 (Пн-Пт)  

Ваше обращение очень важно для нас!"""

    def get_about_bot_message(self) -> str:
        return f"""ℹ️ <b>О боте Dental Map</b>

<b>Версия:</b> 1.0.0
<b>Запущен:</b> 2024 год

<b>Возможности:</b>
🔍 Поиск ближайших стоматологов
📅 Онлайн-запись на приём  
⭐ Система отзывов и рейтингов
🔔 Автоматические напоминания
📍 Поиск по локации

<b>Разработчик:</b> Dental Map Team
<b>Авторские права:</b> © 2024 Dental Map

Бот создан для того, чтобы упростить поиск стоматологических услуг."""


    def get_language_change_message(self) -> str:
        return f"""🌐 <b>Смена языка</b>

Выберите новый язык:"""


    # Dentist-related messages
    def get_dentist_info_message(self, name: str, specialization: str, experience: int, 
                                rating: float, review_count: int, clinic: str, address: str) -> str:
        stars = "⭐" * int(rating) if rating > 0 else "Нет оценок"
        
        return f"""{Emojis.DENTIST} <b>Dr. {name}</b>

<b>Специализация:</b> {specialization}
<b>Опыт:</b> {experience} лет
<b>Рейтинг:</b> {stars} ({review_count} отзывов)

<b>Клиника:</b> {clinic}
<b>Адрес:</b> {address}

Нажмите "Записаться" для записи на прием."""

    def get_dentist_schedule_message(self, dentist_name: str) -> str:
        return f"""{Emojis.APPOINTMENT} <b>Dr. {dentist_name}</b>

Выберите свободное время:"""

    def get_no_available_slots_message(self) -> str:
        return f"""{Emojis.INFO} <b>Нет свободного времени</b>

К сожалению, на выбранные дни нет свободного времени.

Попробуйте выбрать другие дни."""

    # Search filters
    def get_dentist_type_selection_message(self) -> str:
        return f"""{Emojis.DENTIST} <b>Выберите тип стоматолога</b>

Какой тип стоматолога нужен?"""

    def get_working_hours_selection_message(self) -> str:
        return f"""{Emojis.INFO} <b>Выберите время работы</b>

Какое время работы вам удобно?"""

    def get_search_radius_message(self) -> str:
        return f"""{Emojis.LOCATION} <b>Выберите радиус поиска</b>

На каком расстоянии от вас искать?"""

    # Appointment details
    def get_patient_name_request(self) -> str:
        return f"""{Emojis.PROFILE} <b>Введите имя пациента</b>

Для кого записывается прием?"""

    def get_patient_age_request(self) -> str:
        return f"""{Emojis.INFO} <b>Введите ваш возраст</b>

Напишите ваш возраст (например: 25):"""

    def get_complaint_request(self) -> str:
        return f"""{Emojis.INFO} <b>Опишите вашу проблему</b>

Какая у вас проблема? (необязательно):"""

    def get_appointment_confirmation_message(self, details: dict) -> str:
        return f"""{Emojis.INFO} <b>Подтвердите данные</b>

<b>Стоматолог:</b> Dr. {details.get('dentist_name')}
<b>Дата и время:</b> {details.get('datetime')}
<b>Пациент:</b> {details.get('patient_name')}
<b>Возраст:</b> {details.get('age', 'Не указан')}
<b>Телефон:</b> {details.get('phone')}

Данные верны?"""

    def get_user_profile_message(self, name: str, phone: str, location: str, 
                                gender: str, registration_date: str) -> str:
        gender_text = "Мужчина" if gender == "male" else "Женщина"
        return f"""{Emojis.PROFILE} <b>Мой профиль</b>

👤 <b>Имя и фамилия:</b> {name}
📞 <b>Телефон:</b> {phone}
📍 <b>Локация:</b> {location}
👫 <b>Пол:</b> {gender_text}
📅 <b>Дата регистрации:</b> {registration_date}

Используйте кнопки ниже для редактирования профиля или изменения настроек."""
