from app.core.utils.constants import Emojis

class UserTextsUz:
    def get_welcome_message(self, user_name: str) -> str:
        return f"""🦷 <b>Dental Map Bot</b>ga xush kelibsiz, {user_name}!

{Emojis.SEARCH} <b>Stomatolog qidirish</b> - Yaqin atrofdagi stomatologlarni toping
{Emojis.APPOINTMENT} <b>Qabullarim</b> - Qabullaringizni boshqaring
{Emojis.PROFILE} <b>Profilim</b> - Shaxsiy ma'lumotlaringiz
{Emojis.SETTINGS} <b>Sozlamalar</b> - Bot sozlamalarini o'zgartiring

Quyidagi tugmalardan birini tanlang:"""

    def get_phone_request_message(self) -> str:
        return f"""{Emojis.PHONE} <b>Telefon raqamingizni taqdim eting</b>

Qabulga yozilish va stomatologlar bilan bog'lanish uchun telefon raqamingiz kerak.

Telefon raqamini ulashish uchun quyidagi tugmani bosing:"""

    def get_invalid_phone_message(self) -> str:
        return f"""{Emojis.ERROR} <b>Noto'g'ri telefon raqami</b>

Iltimos, telefon raqamingizni to'g'ri formatda kiriting yoki "Telefon raqamini ulashish" tugmasini bosing."""

    def get_location_request_message(self) -> str:
        return f"""{Emojis.LOCATION} <b>Lokatsiyangizni taqdim eting</b>

Yaqin atrofdagi stomatologlarni topish uchun sizning lokatsiyangiz kerak.

GPS lokatsiyasini ulashing yoki qo'lda tanlang:"""

    def get_region_selection_message(self) -> str:
        return f"""{Emojis.LOCATION} <b>Viloyatingizni tanlang</b>

Quyidagi ro'yxatdan o'zingiz yashaydigan viloyatni tanlang:"""

    def get_district_selection_message(self) -> str:
        return f"""{Emojis.LOCATION} <b>Tumaningizni tanlang</b>

Quyidagi ro'yxatdan o'zingiz yashaydigan tumanni tanlang:"""

    def get_registration_complete_message(self) -> str:
        return f"""{Emojis.SUCCESS} <b>Ro'yxatdan o'tish muvaffaqiyatli yakunlandi!</b>

Endi siz botning barcha imkoniyatlaridan foydalanishingiz mumkin:

{Emojis.SEARCH} Yaqin atrofdagi stomatologlarni qidiring
{Emojis.APPOINTMENT} Qabulga yozilib oling
{Emojis.REVIEW} Stomatologlar haqida sharh qoldiring

Boshlash uchun "Stomatolog qidirish" tugmasini bosing."""

    def get_dentist_search_message(self) -> str:
        return f"""{Emojis.SEARCH} <b>Stomatolog qidirish</b>

Qanday stomatolog qidiryapsiz?"""

    def get_no_dentists_found_message(self) -> str:
        return f"""{Emojis.NOT_FOUND} <b>Stomatologlar topilmadi</b>

Afsuski, sizning qidiruv parametrlaringiz bo'yicha stomatolog topilmadi.

Qidiruv parametrlarini o'zgartirib qayta urinib ko'ring."""

    def get_appointment_book_message(self, dentist_name: str) -> str:
        return f"""{Emojis.APPOINTMENT} <b>Qabulga yozilish</b>

<b>Stomatolog:</b> Dr. {dentist_name}

Qabulga yozilish uchun quyidagi ma'lumotlarni to'ldiring:"""

    def get_appointment_success_message(self, dentist_name: str, date_time: str) -> str:
        return f"""{Emojis.SUCCESS} <b>Qabulga muvaffaqiyatli yozildingiz!</b>

<b>Stomatolog:</b> Dr. {dentist_name}
<b>Sana va vaqt:</b> {date_time}

{Emojis.PENDING} Qabulingiz tasdiqlanishini kuting. Tasdiqlangandan so'ng sizga xabar yuboriladi.

{Emojis.INFO} Qabuldan 24 soat va 1 soat oldin sizga eslatma xabarlari yuboriladi."""

    def get_appointment_confirmed_message(self, dentist_name: str, date_time: str, address: str) -> str:
        return f"""{Emojis.CONFIRMED} <b>Qabulingiz tasdiqlandi!</b>

<b>Stomatolog:</b> Dr. {dentist_name}
<b>Sana va vaqt:</b> {date_time}
<b>Manzil:</b> {address}

{Emojis.INFO} Qabuldan oldin belgilangan vaqtda keling."""

    def get_appointment_cancelled_message(self, reason: str = None) -> str:
        message = f"{Emojis.CANCELLED} <b>Qabulingiz bekor qilindi</b>"
        if reason:
            message += f"\n\n<b>Sabab:</b> {reason}"
        message += "\n\nBoshqa vaqtga yozilish uchun qayta qidiruv amalga oshiring."
        return message

    def get_appointment_reminder_24h_message(self, dentist_name: str, date_time: str) -> str:
        return f"""{Emojis.INFO} <b>Qabul eslatmasi</b>

Sizning Dr. {dentist_name} bilan qabulingiz ertaga {date_time} da.

{Emojis.WARNING} Agar qabulga kela olmasangiz, oldindan xabar bering."""

    def get_appointment_reminder_1h_message(self, dentist_name: str) -> str:
        return f"""{Emojis.INFO} <b>Qabul eslatmasi</b>

Sizning Dr. {dentist_name} bilan qabulingiz 1 soatdan keyin boshlanadi.

{Emojis.LOCATION} Yo'lda bo'lishni unutmang!"""

    def get_my_appointments_message(self) -> str:
        return f"""{Emojis.APPOINTMENT} <b>Mening qabullarim</b>

Sizning barcha qabullaringiz ro'yxati:"""

    def get_no_appointments_message(self) -> str:
        return f"""{Emojis.INFO} <b>Qabullar mavjud emas</b>

Sizda hozircha hech qanday qabul yo'q.

Qabulga yozilish uchun "Stomatolog qidirish" tugmasini bosing."""

    def get_review_request_message(self, dentist_name: str) -> str:
        return f"""{Emojis.REVIEW} <b>Sharh qoldiring</b>

Dr. {dentist_name} haqida fikringizni bildiring.

Xizmat sifatini baholang (1-5 yulduz):"""

    def get_review_success_message(self) -> str:
        return f"""{Emojis.SUCCESS} <b>Sharhingiz qabul qilindi!</b>

Sizning fikringiz boshqa foydalanuvchilarga yordam beradi.

Rahmat!"""

    def get_profile_message(self, name: str, phone: str, location: str) -> str:
        return f"""{Emojis.PROFILE} <b>Mening profilim</b>

<b>Ism:</b> {name}
<b>Telefon:</b> {phone}
<b>Lokatsiya:</b> {location}

Profilingizni tahrirlash uchun quyidagi tugmalardan foydalaning:"""

    def get_settings_message(self, language: str) -> str:
        lang_text = "O'zbekcha" if language == 'uz' else "Русский"
        return f"""{Emojis.SETTINGS} <b>Sozlamalar</b>

<b>Til:</b> {lang_text}

Sozlamalarni o'zgartirish uchun quyidagi tugmalardan foydalaning:"""

    def get_help_message(self) -> str:
        return f"""{Emojis.HELP} <b>Yordam</b>

<b>Bot qanday ishlaydi?</b>

1️⃣ <b>Stomatolog qidirish</b>
   - Lokatsiyangiz asosida yaqin stomatologlarni topish
   - Mutaxassislik bo'yicha filtrlash
   - Ish vaqti bo'yicha qidirish

2️⃣ <b>Qabulga yozilish</b>
   - Bo'sh vaqtlarni ko'rish
   - Shaxsiy ma'lumotlarni to'ldirish
   - Tasdiqlanishini kutish

3️⃣ <b>Qabullarni boshqarish</b>
   - Faol qabullarni ko'rish
   - Qabulni bekor qilish
   - Eslatmalar olish

4️⃣ <b>Sharh qoldirish</b>
   - Stomatologga baho berish
   - Tajriba haqida yozish

{Emojis.PHONE} <b>Qo'llab-quvvatlash:</b> @support_username"""

    def get_error_message(self) -> str:
        return f"{Emojis.ERROR} Xatolik yuz berdi. Qayta urinib ko'ring."

    def get_success_message(self) -> str:
        return f"{Emojis.SUCCESS} Muvaffaqiyatli bajarildi!"

    def get_cancelled_message(self) -> str:
        return f"{Emojis.CANCELLED} Jarayon bekor qilindi."

    def get_invalid_input_message(self) -> str:
        return f"{Emojis.WARNING} Noto'g'ri ma'lumot kiritildi. Qayta urinib ko'ring."

    def get_access_denied_message(self) -> str:
        return f"{Emojis.ERROR} Ruxsat berilmagan."

    def get_maintenance_message(self) -> str:
        return f"""{Emojis.WARNING} <b>Texnik ishlar</b>

Bot hozirda texnik ishlar olib borilmoqda.

Biroz kutib, qayta urinib ko'ring."""

    # Dentist-related messages
    def get_dentist_info_message(self, name: str, specialization: str, experience: int, 
                                rating: float, review_count: int, clinic: str, address: str) -> str:
        stars = "⭐" * int(rating) if rating > 0 else "Baho berilmagan"
        
        return f"""{Emojis.DENTIST} <b>Dr. {name}</b>

<b>Mutaxassisligi:</b> {specialization}
<b>Tajriba:</b> {experience} yil
<b>Reyting:</b> {stars} ({review_count} ta sharh)

<b>Klinika:</b> {clinic}
<b>Manzil:</b> {address}

Qabulga yozilish uchun "Yozilish" tugmasini bosing."""

    def get_dentist_schedule_message(self, dentist_name: str) -> str:
        return f"""{Emojis.APPOINTMENT} <b>Dr. {dentist_name}</b>

Bo'sh vaqtlarni tanlang:"""

    def get_no_available_slots_message(self) -> str:
        return f"""{Emojis.INFO} <b>Bo'sh vaqt mavjud emas</b>

Afsuski, tanlangan kunlar uchun bo'sh vaqt yo'q.

Boshqa kunlarni tanlashga harakat qiling."""

    # Search filters
    def get_dentist_type_selection_message(self) -> str:
        return f"""{Emojis.DENTIST} <b>Stomatolog turini tanlang</b>

Qaysi turdagi stomatolog kerak?"""

    def get_working_hours_selection_message(self) -> str:
        return f"""{Emojis.INFO} <b>Ish vaqtini tanlang</b>

Qanday ish vaqti sizga qulay?"""

    def get_search_radius_message(self) -> str:
        return f"""{Emojis.LOCATION} <b>Qidiruv radiusini tanlang</b>

Sizdan qancha masofada qidirilsin?"""

    # Appointment details
    def get_patient_name_request(self) -> str:
        return f"""{Emojis.PROFILE} <b>Bemor ismini kiriting</b>

Kim uchun qabul yozilmoqda?"""

    def get_patient_age_request(self) -> str:
        return f"""{Emojis.INFO} <b>Yoshingizni kiriting</b>

Yoshingizni yozing (masalan: 25):"""

    def get_complaint_request(self) -> str:
        return f"""{Emojis.INFO} <b>Shikoyatingizni yozing</b>

Qanday muammo bor? (ixtiyoriy):"""

    def get_appointment_confirmation_message(self, details: dict) -> str:
        return f"""{Emojis.INFO} <b>Ma'lumotlarni tasdiqlang</b>

<b>Stomatolog:</b> Dr. {details.get('dentist_name')}
<b>Sana va vaqt:</b> {details.get('datetime')}
<b>Bemor:</b> {details.get('patient_name')}
<b>Yosh:</b> {details.get('age', 'Kiritilmagan')}
<b>Telefon:</b> {details.get('phone')}

Ma'lumotlar to'g'rimi?"""