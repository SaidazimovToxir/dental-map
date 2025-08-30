from telebot import types
from app.core.utils.constants import Emojis
from app.presentation.keyboards.base_keyboard import BaseKeyboard
from app.core.models.dentist import DentistTypeEnum, WorkingHoursEnum


class DentistKeyboard(BaseKeyboard):
    def __init__(self):
        super().__init__()

    def get_specialization_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get dentist specialization selection keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            all_btn = types.InlineKeyboardButton(
                "👨‍⚕️ Barchasi", 
                callback_data="spec_all"
            )
            male_btn = types.InlineKeyboardButton(
                "👨 Erkak stomatolog", 
                callback_data="spec_male"
            )
            female_btn = types.InlineKeyboardButton(
                "👩 Ayol stomatolog", 
                callback_data="spec_female"
            )
            children_btn = types.InlineKeyboardButton(
                "🧒 Bolalar stomatologi", 
                callback_data="spec_children"
            )
        else:
            all_btn = types.InlineKeyboardButton(
                "👨‍⚕️ Все", 
                callback_data="spec_all"
            )
            male_btn = types.InlineKeyboardButton(
                "👨 Мужчина-стоматолог", 
                callback_data="spec_male"
            )
            female_btn = types.InlineKeyboardButton(
                "👩 Женщина-стоматолог", 
                callback_data="spec_female"
            )
            children_btn = types.InlineKeyboardButton(
                "🧒 Детский стоматолог", 
                callback_data="spec_children"
            )
        
        keyboard.add(all_btn)
        keyboard.add(male_btn, female_btn)
        keyboard.add(children_btn)
        
        return keyboard

    def get_filter_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get additional filters keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            all_btn = types.InlineKeyboardButton(
                "👥 Barchasi", 
                callback_data="filter_all"
            )
            round_clock_btn = types.InlineKeyboardButton(
                "🕐 24/7 ishlaydigan", 
                callback_data="filter_24_7"
            )
            nearest_btn = types.InlineKeyboardButton(
                f"{Emojis.LOCATION} Eng yaqinlar", 
                callback_data="filter_nearest"
            )
            rated_btn = types.InlineKeyboardButton(
                "⭐ Yuqori baholangan", 
                callback_data="filter_top_rated"
            )
        else:
            all_btn = types.InlineKeyboardButton(
                "👥 Все", 
                callback_data="filter_all"
            )
            round_clock_btn = types.InlineKeyboardButton(
                "🕐 Работающие 24/7", 
                callback_data="filter_24_7"
            )
            nearest_btn = types.InlineKeyboardButton(
                f"{Emojis.LOCATION} Ближайшие", 
                callback_data="filter_nearest"
            )
            rated_btn = types.InlineKeyboardButton(
                "⭐ Высоко оцененные", 
                callback_data="filter_top_rated"
            )
        
        keyboard.add(all_btn)
        keyboard.add(round_clock_btn)
        keyboard.add(nearest_btn, rated_btn)
        
        return keyboard

    def get_dentist_type_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get dentist type selection keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            buttons = [
                types.InlineKeyboardButton("🦷 Barchasi", callback_data="dtype_all"),
                types.InlineKeyboardButton("👨‍⚕️ Erkak", callback_data="dtype_men"),
                types.InlineKeyboardButton("👩‍⚕️ Ayol", callback_data="dtype_women"),
                types.InlineKeyboardButton("👶 Bolalar", callback_data="dtype_children")
            ]
        else:
            buttons = [
                types.InlineKeyboardButton("🦷 Все", callback_data="dtype_all"),
                types.InlineKeyboardButton("👨‍⚕️ Мужчины", callback_data="dtype_men"),
                types.InlineKeyboardButton("👩‍⚕️ Женщины", callback_data="dtype_women"),
                types.InlineKeyboardButton("👶 Детские", callback_data="dtype_children")
            ]
        
        keyboard.add(*buttons)
        return keyboard

    def get_working_hours_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get working hours selection keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            buttons = [
                types.InlineKeyboardButton("⏰ Barchasi", callback_data="hours_all"),
                types.InlineKeyboardButton("🕘 Oddiy", callback_data="hours_regular"),
                types.InlineKeyboardButton("🌙 24/7", callback_data="hours_24_7")
            ]
        else:
            buttons = [
                types.InlineKeyboardButton("⏰ Все", callback_data="hours_all"),
                types.InlineKeyboardButton("🕘 Обычные", callback_data="hours_regular"),
                types.InlineKeyboardButton("🌙 24/7", callback_data="hours_24_7")
            ]
        
        keyboard.add(*buttons)
        return keyboard

    def get_search_radius_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get search radius selection keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=3)
        
        buttons = [
            types.InlineKeyboardButton("1 km", callback_data="radius_1"),
            types.InlineKeyboardButton("5 km", callback_data="radius_5"),
            types.InlineKeyboardButton("10 km", callback_data="radius_10"),
            types.InlineKeyboardButton("25 km", callback_data="radius_25"),
            types.InlineKeyboardButton("50 km", callback_data="radius_50")
        ]
        
        keyboard.add(*buttons)
        return keyboard

    def get_search_again_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get search again keyboard when no results found"""
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        
        if language == 'uz':
            search_again_btn = types.InlineKeyboardButton(
                "🔄 Qayta qidirish",
                callback_data="search_again"
            )
            change_filters_btn = types.InlineKeyboardButton(
                "⚙️ Filtrlarni o'zgartirish",
                callback_data="change_filters"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Orqaga",
                callback_data="back_to_main"
            )
        else:
            search_again_btn = types.InlineKeyboardButton(
                "🔄 Поиск заново",
                callback_data="search_again"
            )
            change_filters_btn = types.InlineKeyboardButton(
                "⚙️ Изменить фильтры",
                callback_data="change_filters"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Назад",
                callback_data="back_to_main"
            )
        
        keyboard.add(search_again_btn)
        keyboard.add(change_filters_btn)
        keyboard.add(back_btn)
        
        return keyboard

    def get_dentist_list_keyboard(self, dentists: list, page: int, total_pages: int, 
                                 language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get dentist list keyboard with pagination"""
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        
        # Dentist buttons
        for dentist in dentists:
            rating_stars = "⭐" * min(int(dentist.average_rating or 0), 5)
            btn_text = f"🦷 Dr. {dentist.full_name}"
            if rating_stars:
                btn_text += f" {rating_stars}"
            if dentist.working_hours_type == WorkingHoursEnum.ROUND_CLOCK:
                btn_text += " 🕐"
            
            btn = types.InlineKeyboardButton(
                btn_text,
                callback_data=f"view_dentist_{dentist.id}"
            )
            keyboard.add(btn)
        
        # Pagination
        if total_pages > 1:
            pagination_row = []
            if page > 0:
                pagination_row.append(
                    types.InlineKeyboardButton("◀️", callback_data=f"dentist_page_{page-1}")
                )
            pagination_row.append(
                types.InlineKeyboardButton(f"📄 {page+1}/{total_pages}", callback_data="noop")
            )
            if page < total_pages - 1:
                pagination_row.append(
                    types.InlineKeyboardButton("▶️", callback_data=f"dentist_page_{page+1}")
                )
            keyboard.row(*pagination_row)
        
        # Actions
        if language == 'uz':
            filter_btn = types.InlineKeyboardButton(
                f"{Emojis.FILTER} Filtr", 
                callback_data="change_filters"
            )
            search_btn = types.InlineKeyboardButton(
                f"{Emojis.SEARCH} Qayta qidirish", 
                callback_data="restart_search"
            )
        else:
            filter_btn = types.InlineKeyboardButton(
                f"{Emojis.FILTER} Фильтр", 
                callback_data="change_filters"
            )
            search_btn = types.InlineKeyboardButton(
                f"{Emojis.SEARCH} Поиск заново", 
                callback_data="restart_search"
            )
        
        keyboard.add(filter_btn, search_btn)
        
        return keyboard

    def get_dentist_profile_keyboard(self, dentist_id: int, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get dentist profile view keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            book_btn = types.InlineKeyboardButton(
                f"{Emojis.APPOINTMENT} Qabulga yozilish",
                callback_data=f"book_appointment_{dentist_id}"
            )
            reviews_btn = types.InlineKeyboardButton(
                f"{Emojis.REVIEW} Sharhlar ({0})",  # Will be updated with actual count
                callback_data=f"view_reviews_{dentist_id}"
            )
            location_btn = types.InlineKeyboardButton(
                f"{Emojis.LOCATION} Lokatsiya",
                callback_data=f"view_location_{dentist_id}"
            )
            call_btn = types.InlineKeyboardButton(
                f"{Emojis.PHONE} Qo'ng'iroq qilish",
                callback_data=f"call_dentist_{dentist_id}"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Orqaga",
                callback_data="back_to_dentist_list"
            )
        else:
            book_btn = types.InlineKeyboardButton(
                f"{Emojis.APPOINTMENT} Записаться",
                callback_data=f"book_appointment_{dentist_id}"
            )
            reviews_btn = types.InlineKeyboardButton(
                f"{Emojis.REVIEW} Отзывы ({0})",
                callback_data=f"view_reviews_{dentist_id}"
            )
            location_btn = types.InlineKeyboardButton(
                f"{Emojis.LOCATION} Локация",
                callback_data=f"view_location_{dentist_id}"
            )
            call_btn = types.InlineKeyboardButton(
                f"{Emojis.PHONE} Позвонить",
                callback_data=f"call_dentist_{dentist_id}"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Назад",
                callback_data="back_to_dentist_list"
            )
        
        keyboard.add(book_btn)
        keyboard.add(reviews_btn, location_btn)
        keyboard.add(call_btn)
        keyboard.add(back_btn)
        
        return keyboard

    def get_dentist_reviews_keyboard(self, dentist_id: int, page: int, total_pages: int, 
                                   can_write_review: bool, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get dentist reviews keyboard"""
        keyboard = types.InlineKeyboardMarkup()
        
        # Write review button if user can write
        if can_write_review:
            if language == 'uz':
                write_btn = types.InlineKeyboardButton(
                    f"✍️ Sharh yozish",
                    callback_data=f"write_review_{dentist_id}"
                )
            else:
                write_btn = types.InlineKeyboardButton(
                    f"✍️ Написать отзыв",
                    callback_data=f"write_review_{dentist_id}"
                )
            keyboard.add(write_btn)
        
        # Pagination for reviews
        if total_pages > 1:
            pagination_row = []
            if page > 0:
                pagination_row.append(
                    types.InlineKeyboardButton("◀️", callback_data=f"reviews_page_{dentist_id}_{page-1}")
                )
            pagination_row.append(
                types.InlineKeyboardButton(f"📄 {page+1}/{total_pages}", callback_data="noop")
            )
            if page < total_pages - 1:
                pagination_row.append(
                    types.InlineKeyboardButton("▶️", callback_data=f"reviews_page_{dentist_id}_{page+1}")
                )
            keyboard.row(*pagination_row)
        
        # Back to dentist profile
        back_text = "🔙 Profilga qaytish" if language == 'uz' else "🔙 К профилю"
        back_btn = types.InlineKeyboardButton(
            back_text,
            callback_data=f"view_dentist_{dentist_id}"
        )
        keyboard.add(back_btn)
        
        return keyboard