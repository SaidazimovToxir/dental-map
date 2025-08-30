from app.core.utils.constants import Emojis

class UserTextsUz:
    def get_welcome_message(self, user_name: str) -> str:
        return f"""🦷 <b>Dental Map Bot</b>ga xush kelibsiz, {user_name}!

{Emojis.SEARCH} <b>Stomatolog qidirish</b> - Yaqin atrofdagi stomatologlarni toping
{Emojis.APPOINTMENT} <b>Qabullarim</b> - Qabullaringizni boshqaring
{Emojis.PROFILE} <b>Profilim</b> - Shaxsiy ma'lumotlaringiz
{Emojis.SETTINGS} <b>Sozlamalar</b> - Bot sozlamalarini o'zgartiring

Quyidagi tugmalardan birini tanlang:"""

    def get_name_request_message(self) -> str:
        return f"""{Emojis.PROFILE} <b>Ismingizni kiriting</b>

Iltimos, ismingizni to'liq kiriting. Bu ma'lumot qabulga yozilish va stomatologlar bilan bog'lanish uchun kerak."""

    def get_invalid_name_message(self) -> str:
        return f"""{Emojis.ERROR} <b>Noto'g'ri ism</b>

Iltimos, ismingizni to'g'ri kiriting (kamida 2 ta harf)."""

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

# Profile related messages
    def get_user_profile_message(self, name: str, phone: str, location: str, 
                                gender: str, age_range: str, registration_date: str) -> str:
        return f"""{Emojis.PROFILE} <b>Mening profilim</b>

👤 <b>Ism-familiya:</b> {name}
📞 <b>Telefon:</b> {phone}
📍 <b>Lokatsiya:</b> {location}
👫 <b>Jins:</b> {gender}
🎂 <b>Yosh:</b> {age_range}
📅 <b>Ro'yxatdan o'tgan:</b> {registration_date}

Profilingizni tahrirlash yoki sozlamalarni o'zgartirish uchun quyidagi tugmalardan foydalaning."""

    def get_edit_profile_message(self) -> str:
        return f"""{Emojis.SETTINGS} <b>Profilni tahrirlash</b>

Qaysi ma'lumotni o'zgartirmoqchisiz?

Kerakli bo'limni tanlang:"""

    def get_name_edit_request_message(self, current_name: str) -> str:
        return f"""{Emojis.SETTINGS} <b>Ism-familiyani o'zgartirish</b>

<b>Joriy ism-familiya:</b> {current_name}

Yangi ism-familiyangizni kiriting:"""

    def get_phone_edit_request_message(self, current_phone: str) -> str:
        return f"""{Emojis.PHONE} <b>Telefon raqamini o'zgartirish</b>

<b>Joriy telefon:</b> {current_phone}

Yangi telefon raqamingizni kiriting yoki pastdagi tugma orqali ulashing:"""

    def get_location_edit_request_message(self) -> str:
        return f"""{Emojis.LOCATION} <b>Lokatsiyani o'zgartirish</b>

Yangi lokatsiyangizni tanlang:"""

    def get_age_edit_request_message(self) -> str:
        return f"""🎂 <b>Yoshingizni tanlang</b>

Quyidagi yoshlar oralig'idan birini tanlang:"""

    def get_gender_edit_request_message(self) -> str:
        return f"""👫 <b>Jinsingizni tanlang</b>

Kerakli bo'limni tanlang:"""

    def get_name_updated_message(self, new_name: str) -> str:
        return f"""{Emojis.SUCCESS} <b>Ism-familiya yangilandi</b>

Yangi ism-familiyangiz: <b>{new_name}</b>"""

    def get_phone_updated_message(self, new_phone: str) -> str:
        return f"""{Emojis.SUCCESS} <b>Telefon raqami yangilandi</b>

Yangi raqamingiz: <b>{new_phone}</b>"""

    def get_gender_updated_message(self, gender: str) -> str:
        gender_text = "Erkak" if gender == "male" else "Ayol"
        return f"""{Emojis.SUCCESS} <b>Jins ma'lumoti yangilandi</b>

Yangi ma'lumot: <b>{gender_text}</b>"""

    def get_age_updated_message(self, age_range: str) -> str:
        return f"""{Emojis.SUCCESS} <b>Yosh ma'lumoti yangilandi</b>

Yangi yosh oralig'i: <b>{age_range}</b>"""

    def get_invalid_name_message(self) -> str:
        return f"""{Emojis.ERROR} <b>Noto'g'ri ism-familiya</b>

Ism-familiya 2 dan 100 ta belgigacha bo'lishi kerak."""

    def get_profile_settings_message(self) -> str:
        return f"""{Emojis.SETTINGS} <b>Profil sozlamalari</b>

Kerakli bo'limni tanlang:"""

    def get_language_change_message(self) -> str:
        return f"""🌐 <b>Tilni o'zgartirish</b>

Yangi tilni tanlang:"""

    def get_notification_settings_message(self) -> str:
        return f"""🔔 <b>Bildirishnoma sozlamalari</b>

Qaysi bildirishnomalrni olishni xohlaysiz?

🔔 - Yoniq
🔕 - O'chiq

Sozlamalarni o'zgartirish uchun tegishli tugmani bosing:"""

    def get_support_contact_message(self) -> str:
        return f"""📞 <b>Yordam xizmati</b>

Savollaringiz yoki murojaatlaringiz bo'lsa, quyidagi usullar bilan bog'laning:

📞 <b>Telefon:</b> +998 90 123 45 67
✉️ <b>Email:</b> support@dentalmap.uz
💬 <b>Telegram:</b> @dentalmap_support

🕐 <b>Ish vaqti:</b> 09:00 - 18:00 (Dush-Juma)

Sizning murojaatingiz biz uchun muhim!"""

    # My reviews messages
    def get_my_reviews_message(self) -> str:
        return f"""{Emojis.REVIEW} <b>Mening sharhlarim</b>

Siz qoldirgan barcha sharhlar:"""

    def get_no_reviews_message(self) -> str:
        return f"""{Emojis.NOT_FOUND} <b>Sharhlar topilmadi</b>

Siz hali hech qanday sharh qoldirmagan ekansiz.

Stomatolog qidirish va qabuldan keyin sharh qoldiring!"""

    def get_review_details_message(self, review_info: dict) -> str:
        stars = "⭐" * review_info['rating']
        return f"""{Emojis.REVIEW} <b>Mening sharhim</b>

<b>Stomatolog:</b> Dr. {review_info['dentist_name']}
<b>Baho:</b> {stars} ({review_info['rating']}/5)
<b>Sana:</b> {review_info['date']}

<b>Izoh:</b>
{review_info['comment'] or 'Izoh qoldirilmagan'}"""

    # Appointment messages  
    def get_my_appointments_message(self) -> str:
        return f"""{Emojis.APPOINTMENT} <b>Mening qabullarim</b>

Sizning barcha qabullaringiz:"""

    def get_no_appointments_message(self) -> str:
        return f"""{Emojis.NOT_FOUND} <b>Qabullar topilmadi</b>

Sizda hozircha faol qabullar yo'q.

Yangi qabulga yozilish uchun stomatolog qidiring!"""

    def get_appointment_details_message(self, appointment_info: dict) -> str:
        status_text = {
            'pending': f"{Emojis.PENDING} Tasdiqlanishni kutish",
            'confirmed': f"{Emojis.CONFIRMED} Tasdiqlangan",
            'completed': f"{Emojis.SUCCESS} Yakunlangan",
            'cancelled': f"{Emojis.CANCELLED} Bekor qilingan",
            'rejected': f"{Emojis.CANCELLED} Rad etilgan"
        }
        
        return f"""{Emojis.APPOINTMENT} <b>Qabul ma'lumotlari</b>

<b>Stomatolog:</b> Dr. {appointment_info['dentist_name']}
<b>Klinika:</b> {appointment_info['clinic_name']}
<b>Sana va vaqt:</b> {appointment_info['datetime']}
<b>Holat:</b> {status_text.get(appointment_info['status'], 'Noma\'lum')}

<b>Murojaat sababi:</b> {appointment_info.get('reason', 'Kiritilmagan')}
<b>Yaratilgan:</b> {appointment_info['created_at']}

<b>Klinika manzili:</b> {appointment_info['clinic_address']}
<b>Telefon:</b> {appointment_info['clinic_phone']}"""

    def get_appointment_cancelled_message(self) -> str:
        return f"""{Emojis.SUCCESS} <b>Qabul bekor qilindi</b>

Sizning qabulingiz muvaffaqiyatli bekor qilindi.

Stomatolog va admin xabardor qilindi."""

    # Settings messages
    def get_settings_message(self) -> str:
        return f"""{Emojis.SETTINGS} <b>Sozlamalar</b>

Bot sozlamalarini o'zgartiring:

🌐 Til - Interface tilini tanlang
🔔 Bildirishnomalar - Bildirishnomalrni sozlang  
🔒 Maxfiylik - Maxfiylik sozlamalaringiz
ℹ️ Bot haqida - Loyiha haqida ma'lumot
❓ Yordam - Foydalanish bo'yicha yordam
📞 Qo'llab-quvvatlash - Bizga murojaat"""

    def get_language_changed_message(self, language: str) -> str:
        lang_text = "O'zbek tili" if language == 'uz' else "Русский язык"
        return f"""{Emojis.SUCCESS} <b>Til o'zgartirildi</b>

Yangi til: <b>{lang_text}</b>

Barcha xabarlar endi tanlangan tilda ko'rsatiladi."""

    def get_privacy_settings_message(self) -> str:
        return f"""🔒 <b>Maxfiylik sozlamalari</b>

Maxfiylik sozlamalaringizni o'zgartiring:

👁 - Ko'rsatish ruxsati bor
🙈 - Ko'rsatish taqiqlangan
💬 - Ruxsat berilgan  
🔇 - Taqiqlangan
📍 - Ulashish yoniq
🚫 - Ulashish o'chiq

Sozlamalarni o'zgartirish uchun tegishli tugmani bosing:"""

    def get_about_bot_message(self) -> str:
        return f"""ℹ️ <b>Dental Map Bot haqida</b>

<b>Versiya:</b> 1.0.0
<b>Ishga tushgan:</b> 2024 yil

<b>Imkoniyatlar:</b>
🔍 Yaqin atrofdagi stomatologlarni topish
📅 Onlayn qabulga yozilish  
⭐ Sharhlar va baholar tizimi
🔔 Avtomatik eslatmalar
📍 Lokatsiya asosida qidirish

<b>Ishlab chiquvchi:</b> Dental Map Team
<b>Mualliflik huquqi:</b> © 2024 Dental Map

Bot sizning stomatologik xizmatlar topishingizni osonlashtirish uchun yaratilgan."""

    def get_help_message(self) -> str:
        return f"""❓ <b>Yordam</b>

<b>Bot qanday ishlaydi:</b>

1️⃣ <b>Ro'yxatdan o'tish</b> - Telefon va lokatsiyangizni kiriting
2️⃣ <b>Qidirish</b> - Kerakli stomatolog turini tanlang
3️⃣ <b>Tanlash</b> - Stomatolog profilini ko'ring va tanlang
4️⃣ <b>Yozilish</b> - Bo'sh vaqtdan birini tanlang
5️⃣ <b>Tasdiqlash</b> - Admin tasdiqlashini kuting
6️⃣ <b>Qabul</b> - Belgilangan vaqtda borib, davolanish oling
7️⃣ <b>Baholash</b> - Xizmat sifatini baholang

<b>Asosiy tugmalar:</b>
🔍 Stomatolog qidirish - Yangi qidirish boshlash
📅 Qabullarim - Sizning barcha qabullaringiz  
👤 Profilim - Shaxsiy ma'lumotlaringiz
⚙️ Sozlamalar - Bot sozlamalari

Qo'shimcha savollar bo'lsa, qo'llab-quvvatlash xizmatiga murojaat qiling."""

    # Appointment messages continuation  
    def get_dentist_schedule_message(self, dentist_name: str) -> str:
        return f"""{Emojis.APPOINTMENT} <b>Qabulga yozilish</b>

<b>Stomatolog:</b> Dr. {dentist_name}

Qaysi kunga yozilmoqchisiz? Quyidagi bo'sh kunlardan birini tanlang:"""

    def get_appointment_time_selection_message(self, dentist_name: str, selected_date: str) -> str:
        return f"""{Emojis.APPOINTMENT} <b>Vaqt tanlash</b>

<b>Stomatolog:</b> Dr. {dentist_name}
<b>Sana:</b> {selected_date}

Bo'sh vaqtlardan birini tanlang:"""

    def get_appointment_confirm_message(self, appointment_info: dict) -> str:
        return f"""{Emojis.APPOINTMENT} <b>Qabulni tasdiqlang</b>

<b>Stomatolog:</b> Dr. {appointment_info['dentist_name']}
<b>Klinika:</b> {appointment_info['clinic_name']}  
<b>Sana va vaqt:</b> {appointment_info['datetime']}
<b>Manzil:</b> {appointment_info['address']}

<b>Sizning ma'lumotlaringiz:</b>
• Ism: {appointment_info['user_name']}
• Telefon: {appointment_info['user_phone']}
• Yosh: {appointment_info.get('user_age', 'Kiritilmagan')}

Barcha ma'lumotlar to'g'ri bo'lsa, qabulni tasdiqlang."""