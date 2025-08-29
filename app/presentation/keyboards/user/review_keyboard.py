from telebot import types
from app.core.utils.constants import Emojis
from app.presentation.keyboards.base_keyboard import BaseKeyboard


class ReviewKeyboard(BaseKeyboard):
    def __init__(self):
        super().__init__()

    def get_rating_keyboard(self, dentist_id: int, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get rating selection keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=5)
        
        # Star rating buttons
        star_buttons = []
        for i in range(1, 6):
            stars = "⭐" * i
            btn = types.InlineKeyboardButton(
                stars,
                callback_data=f"rating_{dentist_id}_{i}"
            )
            star_buttons.append(btn)
        
        keyboard.row(*star_buttons)
        
        # Back button
        back_text = "🔙 Orqaga" if language == 'uz' else "🔙 Назад"
        back_btn = types.InlineKeyboardButton(
            back_text,
            callback_data=f"view_dentist_{dentist_id}"
        )
        keyboard.add(back_btn)
        
        return keyboard

    def get_review_confirmation_keyboard(self, dentist_id: int, rating: int, 
                                       language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get review confirmation keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            add_comment_btn = types.InlineKeyboardButton(
                "💬 Izoh qo'shish",
                callback_data=f"add_comment_{dentist_id}_{rating}"
            )
            submit_btn = types.InlineKeyboardButton(
                f"{Emojis.CONFIRMED} Yuborish",
                callback_data=f"submit_review_{dentist_id}_{rating}_no_comment"
            )
            change_rating_btn = types.InlineKeyboardButton(
                "⭐ Bahoni o'zgartirish",
                callback_data=f"rate_dentist_{dentist_id}"
            )
            cancel_btn = types.InlineKeyboardButton(
                f"{Emojis.CANCELLED} Bekor qilish",
                callback_data=f"view_dentist_{dentist_id}"
            )
        else:
            add_comment_btn = types.InlineKeyboardButton(
                "💬 Добавить комментарий",
                callback_data=f"add_comment_{dentist_id}_{rating}"
            )
            submit_btn = types.InlineKeyboardButton(
                f"{Emojis.CONFIRMED} Отправить",
                callback_data=f"submit_review_{dentist_id}_{rating}_no_comment"
            )
            change_rating_btn = types.InlineKeyboardButton(
                "⭐ Изменить оценку",
                callback_data=f"rate_dentist_{dentist_id}"
            )
            cancel_btn = types.InlineKeyboardButton(
                f"{Emojis.CANCELLED} Отменить",
                callback_data=f"view_dentist_{dentist_id}"
            )
        
        keyboard.add(add_comment_btn)
        keyboard.add(submit_btn)
        keyboard.add(change_rating_btn, cancel_btn)
        
        return keyboard

    def get_comment_actions_keyboard(self, dentist_id: int, rating: int, 
                                   language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get comment actions keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            submit_btn = types.InlineKeyboardButton(
                f"{Emojis.CONFIRMED} Yuborish",
                callback_data=f"submit_review_with_comment_{dentist_id}_{rating}"
            )
            skip_btn = types.InlineKeyboardButton(
                "⏭ Izozsiz yuborish",
                callback_data=f"submit_review_{dentist_id}_{rating}_no_comment"
            )
            cancel_btn = types.InlineKeyboardButton(
                f"{Emojis.CANCELLED} Bekor qilish",
                callback_data=f"view_dentist_{dentist_id}"
            )
        else:
            submit_btn = types.InlineKeyboardButton(
                f"{Emojis.CONFIRMED} Отправить",
                callback_data=f"submit_review_with_comment_{dentist_id}_{rating}"
            )
            skip_btn = types.InlineKeyboardButton(
                "⏭ Без комментария",
                callback_data=f"submit_review_{dentist_id}_{rating}_no_comment"
            )
            cancel_btn = types.InlineKeyboardButton(
                f"{Emojis.CANCELLED} Отменить",
                callback_data=f"view_dentist_{dentist_id}"
            )
        
        keyboard.add(submit_btn)
        keyboard.add(skip_btn)
        keyboard.add(cancel_btn)
        
        return keyboard

    def get_my_reviews_keyboard(self, reviews: list, page: int, total_pages: int, 
                               language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get my reviews list keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        
        # Review buttons
        for review in reviews:
            stars = "⭐" * review.rating
            btn_text = f"{stars} Dr. {review.dentist.full_name}"
            if review.comment:
                btn_text += " 💬"
            
            btn = types.InlineKeyboardButton(
                btn_text,
                callback_data=f"view_my_review_{review.id}"
            )
            keyboard.add(btn)
        
        # Pagination
        if total_pages > 1:
            pagination_row = []
            if page > 0:
                pagination_row.append(
                    types.InlineKeyboardButton("◀️", callback_data=f"my_reviews_page_{page-1}")
                )
            pagination_row.append(
                types.InlineKeyboardButton(f"📄 {page+1}/{total_pages}", callback_data="noop")
            )
            if page < total_pages - 1:
                pagination_row.append(
                    types.InlineKeyboardButton("▶️", callback_data=f"my_reviews_page_{page+1}")
                )
            keyboard.row(*pagination_row)
        
        # Back button
        back_text = "🔙 Profilga" if language == 'uz' else "🔙 К профилю"
        back_btn = types.InlineKeyboardButton(
            back_text,
            callback_data="user_profile"
        )
        keyboard.add(back_btn)
        
        return keyboard

    def get_review_details_keyboard(self, review_id: int, can_edit: bool, 
                                   language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get review details keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if can_edit:
            if language == 'uz':
                edit_btn = types.InlineKeyboardButton(
                    f"{Emojis.SETTINGS} Tahrirlash",
                    callback_data=f"edit_review_{review_id}"
                )
                delete_btn = types.InlineKeyboardButton(
                    f"{Emojis.CANCELLED} O'chirish",
                    callback_data=f"delete_review_{review_id}"
                )
            else:
                edit_btn = types.InlineKeyboardButton(
                    f"{Emojis.SETTINGS} Редактировать",
                    callback_data=f"edit_review_{review_id}"
                )
                delete_btn = types.InlineKeyboardButton(
                    f"{Emojis.CANCELLED} Удалить",
                    callback_data=f"delete_review_{review_id}"
                )
            
            keyboard.add(edit_btn, delete_btn)
        
        # Back button
        back_text = "🔙 Sharhlarimga" if language == 'uz' else "🔙 К отзывам"
        back_btn = types.InlineKeyboardButton(
            back_text,
            callback_data="my_reviews"
        )
        keyboard.add(back_btn)
        
        return keyboard

    def get_delete_confirmation_keyboard(self, review_id: int, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get review delete confirmation keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            confirm_btn = types.InlineKeyboardButton(
                f"{Emojis.CONFIRMED} Ha, o'chirish",
                callback_data=f"confirm_delete_review_{review_id}"
            )
            cancel_btn = types.InlineKeyboardButton(
                "🔙 Orqaga",
                callback_data=f"view_my_review_{review_id}"
            )
        else:
            confirm_btn = types.InlineKeyboardButton(
                f"{Emojis.CONFIRMED} Да, удалить",
                callback_data=f"confirm_delete_review_{review_id}"
            )
            cancel_btn = types.InlineKeyboardButton(
                "🔙 Назад",
                callback_data=f"view_my_review_{review_id}"
            )
        
        keyboard.add(confirm_btn, cancel_btn)
        
        return keyboard

    def get_edit_review_keyboard(self, review_id: int, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get edit review options keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            rating_btn = types.InlineKeyboardButton(
                "⭐ Bahoni o'zgartirish",
                callback_data=f"edit_review_rating_{review_id}"
            )
            comment_btn = types.InlineKeyboardButton(
                "💬 Izohni o'zgartirish",
                callback_data=f"edit_review_comment_{review_id}"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Orqaga",
                callback_data=f"view_my_review_{review_id}"
            )
        else:
            rating_btn = types.InlineKeyboardButton(
                "⭐ Изменить оценку",
                callback_data=f"edit_review_rating_{review_id}"
            )
            comment_btn = types.InlineKeyboardButton(
                "💬 Изменить комментарий",
                callback_data=f"edit_review_comment_{review_id}"
            )
            back_btn = types.InlineKeyboardButton(
                "🔙 Назад",
                callback_data=f"view_my_review_{review_id}"
            )
        
        keyboard.add(rating_btn)
        keyboard.add(comment_btn)
        keyboard.add(back_btn)
        
        return keyboard