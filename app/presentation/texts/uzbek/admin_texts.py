from app.core.utils.constants import Emojis

class AdminTextsUz:
    def get_admin_welcome_message(self, admin_name: str, role: str) -> str:
        role_text = "Super Admin" if role == "super_admin" else "Moderator"
        
        return f"""🔐 <b>Admin Panel</b>

Salom, {admin_name}!
Rol: <b>{role_text}</b>

{Emojis.DENTIST} <b>Stomatologlar</b> - Stomatologlarni boshqarish
{Emojis.PROFILE} <b>Foydalanuvchilar</b> - Mijozlarni ko'rish
{Emojis.APPOINTMENT} <b>Qabullar</b> - Qabullarni boshqarish
{Emojis.REVIEW} <b>Sharhlar</b> - Sharhlarni moderatsiya qilish
{Emojis.PAYMENT} <b>To'lovlar</b> - To'lovlarni boshqarish
📊 <b>Statistika</b> - Hisobotlar va tahlil
📢 <b>Xabar yuborish</b> - Ommaviy xabarlar

Quyidagi tugmalardan foydalaning:"""

    def get_dentist_management_message(self) -> str:
        return f"""{Emojis.DENTIST} <b>Stomatologlarni boshqarish</b>

Kerakli bo'limni tanlang:

{Emojis.PENDING} <b>Kutilayotganlar</b> - Tasdiqlashni kutayotgan arizalar
{Emojis.CONFIRMED} <b>Tasdiqlangan</b> - Faol stomatologlar
{Emojis.SEARCH} <b>Qidirish</b> - Stomatolog qidirish
📊 <b>Statistika</b> - Umumiy ma'lumotlar"""

    def get_pending_dentists_message(self, count: int) -> str:
        return f"""{Emojis.PENDING} <b>Kutilayotgan arizalar ({count})</b>

Tasdiqlash uchun kutayotgan stomatolog arizalari:"""

    def get_no_pending_dentists_message(self) -> str:
        return f"""{Emojis.INFO} <b>Kutilayotgan arizalar yo'q</b>

Hozirda tasdiqlash uchun kutayotgan stomatolog arizalari mavjud emas."""

    def get_dentist_detail_message(self, dentist_info: dict) -> str:
        return f"""{Emojis.DENTIST} <b>Stomatolog ma'lumotlari</b>

<b>Ism:</b> {dentist_info['name']}
<b>Telefon:</b> {dentist_info['phone']}
<b>Mutaxassisligi:</b> {dentist_info['specialization']}
<b>Tajriba:</b> {dentist_info['experience']} yil

<b>Klinika:</b> {dentist_info['clinic_name']}
<b>Manzil:</b> {dentist_info['clinic_address']}
<b>Lokatsiya:</b> {dentist_info['location']}

<b>Holat:</b> {dentist_info['status']}
<b>Ro'yxatdan o'tgan:</b> {dentist_info['created_at']}

{dentist_info.get('bio', '')}"""

    def get_dentist_approved_message(self, dentist_name: str) -> str:
        return f"""{Emojis.SUCCESS} <b>Stomatolog tasdiqlandi</b>

Dr. {dentist_name} muvaffaqiyatli tasdiqlandi va tizimda faollashtrildi.

Stomatologga xabar yuborildi."""

    def get_dentist_rejected_message(self, dentist_name: str) -> str:
        return f"""{Emojis.CANCELLED} <b>Stomatolog rad etildi</b>

Dr. {dentist_name} arizasi rad etildi.

Stomatologga sabab bilan xabar yuborildi."""

    def get_user_management_message(self) -> str:
        return f"""{Emojis.PROFILE} <b>Foydalanuvchilarni boshqarish</b>

Kerakli bo'limni tanlang:

{Emojis.SUCCESS} <b>Faol foydalanuvchilar</b> - Oxirgi 30 kun ichida faol
{Emojis.SEARCH} <b>Qidirish</b> - Foydalanuvchi qidirish
📊 <b>Statistika</b> - Umumiy ma'lumotlar
📄 <b>Eksport</b> - Ma'lumotlarni eksport qilish"""

    def get_active_users_message(self, count: int) -> str:
        return f"""{Emojis.SUCCESS} <b>Faol foydalanuvchilar ({count})</b>

Oxirgi 30 kun ichida faol bo'lgan foydalanuvchilar ro'yxati:"""

    def get_user_detail_message(self, user_info: dict) -> str:
        return f"""{Emojis.PROFILE} <b>Foydalanuvchi ma'lumotlari</b>

<b>Ism:</b> {user_info['name']}
<b>Telefon:</b> {user_info.get('phone', 'Kiritilmagan')}
<b>Telegram:</b> @{user_info.get('username', 'Yo\'q')}
<b>Lokatsiya:</b> {user_info.get('location', 'Kiritilmagan')}

<b>Ro'yxatdan o'tgan:</b> {user_info['created_at']}
<b>Oxirgi faollik:</b> {user_info.get('last_activity', 'Ma\'lum emas')}
<b>Xabarlar soni:</b> {user_info.get('message_count', 0)}

<b>Qabullar soni:</b> {user_info.get('appointments_count', 0)}
<b>Sharhlar soni:</b> {user_info.get('reviews_count', 0)}"""

    def get_appointment_management_message(self) -> str:
        return f"""{Emojis.APPOINTMENT} <b>Qabullarni boshqarish</b>

Kerakli bo'limni tanlang:

{Emojis.PENDING} <b>Kutilayotgan</b> - Tasdiqlashni kutayotgan qabullar
📅 <b>Bugungi</b> - Bugungi qabullar
{Emojis.SEARCH} <b>Qidirish</b> - Qabul qidirish
📊 <b>Statistika</b> - Umumiy ma'lumotlar"""

    def get_pending_appointments_message(self, count: int) -> str:
        return f"""{Emojis.PENDING} <b>Kutilayotgan qabullar ({count})</b>

Tasdiqlash uchun kutayotgan qabullar ro'yxati:"""

    def get_today_appointments_message(self, count: int) -> str:
        return f"""📅 <b>Bugungi qabullar ({count})</b>

Bugun rejalashtirilgan qabullar ro'yxati:"""

    def get_appointment_detail_message(self, appointment_info: dict) -> str:
        return f"""{Emojis.APPOINTMENT} <b>Qabul tafsilotlari</b>

<b>Bemor:</b> {appointment_info['patient_name']}
<b>Telefon:</b> {appointment_info['patient_phone']}
<b>Yosh:</b> {appointment_info.get('patient_age', 'Kiritilmagan')}

<b>Stomatolog:</b> Dr. {appointment_info['dentist_name']}
<b>Klinika:</b> {appointment_info['clinic_name']}

<b>Sana:</b> {appointment_info['appointment_date']}
<b>Holat:</b> {appointment_info['status']}
<b>Yaratilgan:</b> {appointment_info['created_at']}

<b>Shikoyat:</b> {appointment_info.get('complaint', 'Kiritilmagan')}"""

    def get_statistics_message(self, stats: dict) -> str:
        return f"""📊 <b>Umumiy statistika</b>

👥 <b>Foydalanuvchilar:</b>
   • Jami: {stats.get('total_users', 0)}
   • Faol (30 kun): {stats.get('active_users_30d', 0)}
   • Faol (7 kun): {stats.get('active_users_7d', 0)}

🦷 <b>Stomatologlar:</b>
   • Jami: {stats.get('total_dentists', 0)}
   • Tasdiqlangan: {stats.get('approved_dentists', 0)}
   • Kutilayotgan: {stats.get('pending_dentists', 0)}
   • Faol obuna: {stats.get('active_subscriptions', 0)}

📅 <b>Qabullar:</b>
   • Jami: {stats.get('total_appointments', 0)}
   • Bugun: {stats.get('today_appointments', 0)}
   • Kutilayotgan: {stats.get('pending_appointments', 0)}
   • Yakunlangan: {stats.get('completed_appointments', 0)}

💰 <b>To'lovlar:</b>
   • Jami daromad: {stats.get('total_revenue', 0):,.0f} so'm
   • Bu oy: {stats.get('monthly_revenue', 0):,.0f} so'm
   • Muvaffaqiyatli: {stats.get('successful_payments', 0)}

⭐ <b>Sharhlar:</b>
   • Jami: {stats.get('total_reviews', 0)}
   • Kutilayotgan: {stats.get('pending_reviews', 0)}
   • O'rtacha baho: {stats.get('average_rating', 0):.1f}/5"""

    def get_broadcast_message(self) -> str:
        return f"""📢 <b>Ommaviy xabar yuborish</b>

Kimga xabar yuborishni tanlang:

👥 <b>Barcha foydalanuvchilar</b> - Barcha mijozlar
🦷 <b>Barcha stomatologlar</b> - Barcha stomatologlar
🎯 <b>Faol foydalanuvchilar</b> - Oxirgi 7 kun ichida faol
💎 <b>Premium stomatologlar</b> - Faol obunali stomatologlar

<b>Diqqat:</b> Xabar barcha tanlangan foydalanuvchilarga yuboriladi."""

    def get_broadcast_compose_message(self, target: str) -> str:
        return f"""📝 <b>Xabar yozish</b>

<b>Kimga:</b> {target}

Yuborilishi kerak bo'lgan xabarni yozing:

<b>Eslatma:</b>
- HTML formatni ishlatishingiz mumkin
- Rasmlar qo'shishingiz mumkin
- Tugmalar qo'shishingiz mumkin"""

    def get_broadcast_preview_message(self, target: str, message: str, recipients_count: int) -> str:
        return f"""👁 <b>Xabar ko'rib chiqish</b>

<b>Kimga:</b> {target}
<b>Qabul qiluvchilar soni:</b> {recipients_count}

<b>Xabar:</b>
{message}

Xabarni yuborishni tasdiqlaysizmi?"""

    def get_broadcast_sent_message(self, sent_count: int, failed_count: int) -> str:
        return f"""{Emojis.SUCCESS} <b>Xabar yuborildi</b>

✅ Yuborildi: {sent_count}
❌ Yuborilmadi: {failed_count}

Xabar muvaffaqiyatli tarqatildi."""

    def get_help_message(self, role: str) -> str:
        base_help = f"""❓ <b>Admin yordam</b>

<b>Asosiy buyruqlar:</b>
• <code>/start</code> - Admin panelni ochish
• <code>/help</code> - Yordam ko'rsatish
• <code>/stats</code> - Tezkor statistika

<b>Mavjud bo'limlar:</b>
🦷 <b>Stomatologlar</b> - Arizalarni tasdiqlash/rad etish
👥 <b>Foydalanuvchilar</b> - Mijozlar ma'lumotlari
📅 <b>Qabullar</b> - Qabullarni boshqarish
⭐ <b>Sharhlar</b> - Moderatsiya qilish"""

        if role == "super_admin":
            base_help += f"""

<b>Super Admin imkoniyatlari:</b>
💰 <b>To'lovlar</b> - To'lov tizimini boshqarish
📊 <b>Statistika</b> - Batafsil hisobotlar
📢 <b>Xabar yuborish</b> - Ommaviy xabarlar
⚙️ <b>Sozlamalar</b> - Tizim sozlamalari
👨‍💼 <b>Admin qo'shish</b> - Yangi adminlar yaratish"""

        return base_help

    def get_error_message(self) -> str:
        return f"{Emojis.ERROR} Xatolik yuz berdi. Qayta urinib ko'ring."

    def get_success_message(self) -> str:
        return f"{Emojis.SUCCESS} Muvaffaqiyatli bajarildi!"

    def get_access_denied_message(self) -> str:
        return f"{Emojis.ACCESS_DENIED} Sizda bu amal uchun ruxsat yo'q."

    def get_not_found_message(self, item_type: str) -> str:
        return f"{Emojis.NOT_FOUND} {item_type} topilmadi."

    def get_confirmation_message(self, action: str) -> str:
        return f"{Emojis.WARNING} <b>Tasdiqlash</b>\n\n{action}\n\nDavom etishni xohlaysizmi?"

    # Review moderation
    def get_review_moderation_message(self) -> str:
        return f"""{Emojis.REVIEW} <b>Sharhlarni moderatsiya qilish</b>

Kerakli bo'limni tanlang:

{Emojis.PENDING} <b>Kutilayotgan</b> - Tasdiqlanmagan sharhlar
{Emojis.WARNING} <b>Shikoyatlar</b> - Noto'g'ri sharhlar
📊 <b>Statistika</b> - Sharh statistikasi
🔍 <b>Qidirish</b> - Sharh qidirish"""

    def get_pending_reviews_message(self, count: int) -> str:
        return f"""{Emojis.PENDING} <b>Kutilayotgan sharhlar ({count})</b>

Moderatsiya uchun kutayotgan sharhlar:"""

    def get_review_detail_message(self, review_info: dict) -> str:
        stars = "⭐" * review_info['rating'] + "☆" * (5 - review_info['rating'])
        
        return f"""{Emojis.REVIEW} <b>Sharh tafsilotlari</b>

<b>Stomatolog:</b> Dr. {review_info['dentist_name']}
<b>Bemor:</b> {review_info['patient_name']}
<b>Baho:</b> {stars} ({review_info['rating']}/5)

<b>Sharh:</b>
{review_info.get('comment', 'Sharh yozilmagan')}

<b>Sana:</b> {review_info['created_at']}
<b>Qabul ID:</b> #{review_info['appointment_id']}"""

    def get_review_approved_message(self) -> str:
        return f"{Emojis.SUCCESS} Sharh tasdiqlandi va ko'rinadi."

    def get_review_rejected_message(self) -> str:
        return f"{Emojis.CANCELLED} Sharh rad etildi va yashirildi."

    # Payment management
    def get_payment_management_message(self) -> str:
        return f"""{Emojis.PAYMENT} <b>To'lovlarni boshqarish</b>

Kerakli bo'limni tanlang:

💰 <b>To'lovlar</b> - Barcha to'lovlar
{Emojis.SUCCESS} <b>Muvaffaqiyatli</b> - To'langan obunalar
{Emojis.PENDING} <b>Kutilayotgan</b> - Jarayonda
❌ <b>Muvaffaqiyatsiz</b> - Xatolik bo'lgan
📊 <b>Hisobotlar</b> - Moliyaviy hisobotlar"""

    def get_payment_stats_message(self, stats: dict) -> str:
        return f"""💰 <b>To'lov statistikasi</b>

📈 <b>Umumiy:</b>
• Jami to'lovlar: {stats.get('total_payments', 0)}
• Muvaffaqiyatli: {stats.get('successful_payments', 0)}
• Muvaffaqiyatsiz: {stats.get('failed_payments', 0)}
• Muvaffaqiyat darajasi: {stats.get('success_rate', 0):.1f}%

💵 <b>Daromad:</b>
• Jami: {stats.get('total_revenue', 0):,.0f} so'm
• Bu oy: {stats.get('monthly_revenue', 0):,.0f} so'm
• O'rtacha to'lov: {stats.get('average_payment', 0):,.0f} so'm

📊 <b>To'lov usullari:</b>
• Click: {stats.get('click_payments', 0)}
• Payme: {stats.get('payme_payments', 0)}
• UzCard: {stats.get('uzcard_payments', 0)}"""

    def get_export_options_message(self) -> str:
        return f"""📄 <b>Ma'lumotlarni eksport qilish</b>

Qaysi ma'lumotlarni eksport qilmoqchisiz?

👥 <b>Foydalanuvchilar</b> - Barcha mijozlar ro'yxati
🦷 <b>Stomatologlar</b> - Stomatologlar ma'lumotlari
📅 <b>Qabullar</b> - Qabullar tarixi
💰 <b>To'lovlar</b> - To'lovlar hisoboti
⭐ <b>Sharhlar</b> - Sharhlar va baholar

<b>Format:</b> Excel (.xlsx)"""

    def get_export_generating_message(self) -> str:
        return f"{Emojis.LOADING} Fayl tayyorlanmoqda... Iltimos, kuting."

    def get_export_ready_message(self, file_type: str, records_count: int) -> str:
        return f"""{Emojis.SUCCESS} <b>Eksport tayyor</b>

Fayl turi: {file_type}
Yozuvlar soni: {records_count}

Faylni yuklab olish uchun pastdagi tugmani bosing."""