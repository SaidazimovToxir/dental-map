from telebot import types
from typing import List
from app.core.utils.constants import CallbackPrefix, Emojis

class DentistKeyboard:
    def get_dentist_type_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get dentist type selection keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            all_btn = types.InlineKeyboardButton(
                f"{Emojis.DENTIST_ALL} Barchasi", 
                callback_data=f"{CallbackPrefix.DENTIST_TYPE_SELECT}all"
            )
            men_btn = types.InlineKeyboardButton(
                f"{Emojis.DENTIST_MEN} Erkaklar", 
                callback_data=f"{CallbackPrefix.DENTIST_TYPE_SELECT}men"
            )
            women_btn = types.InlineKeyboardButton(
                f"{Emojis.DENTIST_WOMEN} Ayollar", 
                callback_data=f"{CallbackPrefix.DENTIST_TYPE_SELECT}women"
            )
            children_btn = types.InlineKeyboardButton(
                f"{Emojis.DENTIST_CHILDREN} Bolalar", 
                callback_data=f"{CallbackPrefix.DENTIST_TYPE_SELECT}children"
            )
        else:
            all_btn = types.InlineKeyboardButton(
                f"{Emojis.DENTIST_ALL} Все", 
                callback_data=f"{CallbackPrefix.DENTIST_TYPE_SELECT}all"
            )
            men_btn = types.InlineKeyboardButton(
                f"{Emojis.DENTIST_MEN} Мужчины", 
                callback_data=f"{CallbackPrefix.DENTIST_TYPE_SELECT}men"
            )
            women_btn = types.InlineKeyboardButton(
                f"{Emojis.DENTIST_WOMEN} Женщины", 
                callback_data=f"{CallbackPrefix.DENTIST_TYPE_SELECT}women"
            )
            children_btn = types.InlineKeyboardButton(
                f"{Emojis.DENTIST_CHILDREN} Дети", 
                callback_data=f"{CallbackPrefix.DENTIST_TYPE_SELECT}children"
            )
        
        keyboard.add(all_btn)
        keyboard.add(men_btn, women_btn)
        keyboard.add(children_btn)
        
        return keyboard

    def get_working_hours_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get working hours selection keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        
        if language == 'uz':
            all_btn = types.InlineKeyboardButton(
                "🕐 Barchasi", 
                callback_data=f"{CallbackPrefix.WORKING_HOURS_SELECT}all"
            )
            regular_btn = types.InlineKeyboardButton(
                "🕘 Oddiy vaqt", 
                callback_data=f"{CallbackPrefix.WORKING_HOURS_SELECT}regular"
            )
            full_time_btn = types.InlineKeyboardButton(
                "🕐 24/7", 
                callback_data=f"{CallbackPrefix.WORKING_HOURS_SELECT}24_7"
            )
        else:
            all_btn = types.InlineKeyboardButton(
                "🕐 Все", 
                callback_data=f"{CallbackPrefix.WORKING_HOURS_SELECT}all"
            )
            regular_btn = types.InlineKeyboardButton(
                "🕘 Обычное время", 
                callback_data=f"{CallbackPrefix.WORKING_HOURS_SELECT}regular"
            )
            full_time_btn = types.InlineKeyboardButton(
                "🕐 24/7", 
                callback_data=f"{CallbackPrefix.WORKING_HOURS_SELECT}24_7"
            )
        
        keyboard.add(all_btn)
        keyboard.add(regular_btn)
        keyboard.add(full_time_btn)
        
        return keyboard

    def get_search_radius_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get search radius selection keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=3)
        
        radius_options = [5, 10, 15, 25, 50]
        buttons = []
        
        for radius in radius_options:
            btn = types.InlineKeyboardButton(
                f"📍 {radius} km", 
                callback_data=f"radius_{radius}"
            )
            buttons.append(btn)
        
        # Add buttons in rows of 3
        for i in range(0, len(buttons), 3):
            row = buttons[i:i+3]
            keyboard.row(*row)
        
        return keyboard

    def get_search_results_keyboard(self, dentists: List, page: int, total_pages: int, 
                                   language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get search results keyboard with dentist list and pagination"""
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        
        # Add dentist selection buttons
        for dentist in dentists:
            btn_text = f"🦷 Dr. {dentist.full_name}"
            if dentist.rating > 0:
                btn_text += f" ⭐{dentist.rating:.1f}"
            
            btn = types.InlineKeyboardButton(
                btn_text, 
                callback_data=f"{CallbackPrefix.DENTIST_SELECT}{dentist.id}"
            )
            keyboard.add(btn)
        
        # Add pagination buttons if needed
        if total_pages > 1:
            pagination_row = []
            
            if page > 0:
                prev_btn = types.InlineKeyboardButton(
                    "◀️ Oldingi" if language == 'uz' else "◀️ Назад", 
                    callback_data="page_prev"
                )
                pagination_row.append(prev_btn)
            
            # Current page indicator
            page_btn = types.InlineKeyboardButton(
                f"📄 {page + 1}/{total_pages}", 
                callback_data="page_current"
            )
            pagination_row.append(page_btn)
            
            if page < total_pages - 1:
                next_btn = types.InlineKeyboardButton(
                    "Keyingi ▶️" if language == 'uz' else "Далее ▶️", 
                    callback_data="page_next"
                )
                pagination_row.append(next_btn)
            
            keyboard.row(*pagination_row)
        
        # Add new search button
        new_search_btn = types.InlineKeyboardButton(
            "🔄 Yangi qidiruv" if language == 'uz' else "🔄 Новый поиск", 
            callback_data="new_search"
        )
        keyboard.add(new_search_btn)
        
        return keyboard

    def get_dentist_detail_keyboard(self, dentist_id: int, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get keyboard for dentist detail view"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            book_btn = types.InlineKeyboardButton(
                f"{Emojis.APPOINTMENT} Yozilish", 
                callback_data=f"{CallbackPrefix.APPOINTMENT_BOOK}{dentist_id}"
            )
            reviews_btn = types.InlineKeyboardButton(
                f"{Emojis.REVIEW} Sharhlar", 
                callback_data=f"reviews_{dentist_id}"
            )
            call_btn = types.InlineKeyboardButton(
                f"{Emojis.PHONE} Qo'ng'iroq", 
                callback_data=f"call_{dentist_id}"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Orqaga", 
                callback_data="back_to_search"
            )
        else:
            book_btn = types.InlineKeyboardButton(
                f"{Emojis.APPOINTMENT} Записаться", 
                callback_data=f"{CallbackPrefix.APPOINTMENT_BOOK}{dentist_id}"
            )
            reviews_btn = types.InlineKeyboardButton(
                f"{Emojis.REVIEW} Отзывы", 
                callback_data=f"reviews_{dentist_id}"
            )
            call_btn = types.InlineKeyboardButton(
                f"{Emojis.PHONE} Позвонить", 
                callback_data=f"call_{dentist_id}"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Назад", 
                callback_data="back_to_search"
            )
        
        keyboard.add(book_btn)
        keyboard.add(reviews_btn, call_btn)
        keyboard.add(back_btn)
        
        return keyboard

    def get_search_again_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get keyboard for starting new search"""
        keyboard = types.InlineKeyboardMarkup()
        
        if language == 'uz':
            search_btn = types.InlineKeyboardButton(
                "🔍 Qayta qidirish", 
                callback_data="new_search"
            )
        else:
            search_btn = types.InlineKeyboardButton(
                "🔍 Поиск заново", 
                callback_data="new_search"
            )
        
        keyboard.add(search_btn)
        return keyboard

    def get_filter_keyboard(self, current_filters: dict, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get advanced filter keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        
        if language == 'uz':
            type_btn = types.InlineKeyboardButton(
                f"👥 Tur: {current_filters.get('type', 'Barchasi')}", 
                callback_data="filter_type"
            )
            hours_btn = types.InlineKeyboardButton(
                f"🕐 Vaqt: {current_filters.get('hours', 'Barchasi')}", 
                callback_data="filter_hours"
            )
            radius_btn = types.InlineKeyboardButton(
                f"📍 Radius: {current_filters.get('radius', '10')} km", 
                callback_data="filter_radius"
            )
            rating_btn = types.InlineKeyboardButton(
                f"⭐ Reyting: {current_filters.get('rating', 'Barchasi')}", 
                callback_data="filter_rating"
            )
            search_btn = types.InlineKeyboardButton(
                "🔍 Qidirish", 
                callback_data="apply_filters"
            )
        else:
            type_btn = types.InlineKeyboardButton(
                f"👥 Тип: {current_filters.get('type', 'Все')}", 
                callback_data="filter_type"
            )
            hours_btn = types.InlineKeyboardButton(
                f"🕐 Время: {current_filters.get('hours', 'Все')}", 
                callback_data="filter_hours"
            )
            radius_btn = types.InlineKeyboardButton(
                f"📍 Радиус: {current_filters.get('radius', '10')} км", 
                callback_data="filter_radius"
            )
            rating_btn = types.InlineKeyboardButton(
                f"⭐ Рейтинг: {current_filters.get('rating', 'Все')}", 
                callback_data="filter_rating"
            )
            search_btn = types.InlineKeyboardButton(
                "🔍 Поиск", 
                callback_data="apply_filters"
            )
        
        keyboard.add(type_btn)
        keyboard.add(hours_btn)
        keyboard.add(radius_btn)
        keyboard.add(rating_btn)
        keyboard.add(search_btn)
        
        return keyboard