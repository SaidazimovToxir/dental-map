from telebot import types
from app.config.database import get_db_session
from app.presentation.handlers.base_handler import BaseHandler
from app.presentation.keyboards.user.appointment_keyboard import AppointmentKeyboard
from app.presentation.texts.uzbek.user_texts import UserTextsUz
from app.presentation.texts.russian.user_texts import UserTextsRu
from app.core.services import ReviewService, AppointmentService
from app.core.models.appointment import AppointmentStatusEnum
from app.core.utils.enums import UserStateEnum
from app.core.utils.constants import Emojis
from app.config.bot_config import bot

class ReviewHandler(BaseHandler):
    def __init__(self):
        super().__init__()
        self.appointment_keyboard = AppointmentKeyboard()
        self.texts_uz = UserTextsUz()
        self.texts_ru = UserTextsRu()

    def handle_start_review(self, call: types.CallbackQuery):
        """Handle start review process"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse appointment ID
                appointment_id = int(call.data.split('_')[1])  # rate_123
                
                appointment_service = AppointmentService(db)
                appointment = appointment_service.get_by_id(appointment_id)
                
                if not appointment or appointment.user_id != user.id:
                    self.answer_callback_query(call.id, "Qabul topilmadi", show_alert=True)
                    return
                
                if appointment.status != AppointmentStatusEnum.COMPLETED:
                    self.answer_callback_query(call.id, "Faqat yakunlangan qabullar uchun sharh qoldirish mumkin", show_alert=True)
                    return
                
                # Check if review already exists
                review_service = ReviewService(db)
                existing_review = review_service.get_review_by_appointment(appointment_id)
                
                if existing_review:
                    self.answer_callback_query(call.id, "Bu qabul uchun sharh mavjud", show_alert=True)
                    return
                
                # Save appointment ID for review
                self.update_user_data(user.telegram_id, 'review_appointment_id', appointment_id)
                self.set_user_state(user.telegram_id, UserStateEnum.AWAITING_REVIEW.value)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Show rating selection
                review_text = texts.get_review_request_message(appointment.dentist.full_name)
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=review_text,
                    reply_markup=self.appointment_keyboard.get_rating_keyboard(appointment_id, user.language)
                )
                
                self.log_user_action(user.telegram_id, f"REVIEW_STARTED_{appointment_id}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "start_review")

    def handle_rating_selection(self, call: types.CallbackQuery):
        """Handle rating selection"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse rating data
                data_parts = call.data.split('_')  # rating_123_5
                appointment_id = int(data_parts[1])
                rating = int(data_parts[2])
                
                if not (1 <= rating <= 5):
                    self.answer_callback_query(call.id, "Noto'g'ri baho", show_alert=True)
                    return
                
                # Save rating
                self.update_user_data(user.telegram_id, 'review_rating', rating)
                self.update_user_data(user.telegram_id, 'review_appointment_id', appointment_id)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Ask for comment
                stars = "⭐" * rating
                if user.language == 'uz':
                    comment_text = (
                        f"{Emojis.REVIEW} <b>Sharh qoldiring</b>\n\n"
                        f"Sizning bahongiz: {stars} ({rating}/5)\n\n"
                        f"Iltimos, tajribangiz haqida batafsil yozing (ixtiyoriy):"
                    )
                else:
                    comment_text = (
                        f"{Emojis.REVIEW} <b>Оставьте отзыв</b>\n\n"
                        f"Ваша оценка: {stars} ({rating}/5)\n\n"
                        f"Пожалуйста, напишите подробно о вашем опыте (необязательно):"
                    )
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=comment_text,
                    reply_markup=self._get_skip_comment_keyboard(appointment_id, user.language)
                )
                
                self.log_user_action(user.telegram_id, f"REVIEW_RATING_SELECTED_{rating}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "rating_selection")

    def handle_review_comment(self, message: types.Message):
        """Handle review comment input"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                
                state = self.get_user_state(user.telegram_id)
                if state != UserStateEnum.AWAITING_REVIEW.value:
                    return
                
                comment = message.text.strip() if message.text else ""
                
                if len(comment) > 1000:
                    self.send_message(
                        chat_id=message.chat.id,
                        text="Sharh juda uzun. Iltimos, qisqaroq yozing (1000 belgigacha)."
                    )
                    return
                
                # Save comment and create review
                self._create_review(message.chat.id, user, comment)

        except Exception as e:
            self.handle_error(e, message.from_user.id, "review_comment")

    def handle_skip_comment(self, call: types.CallbackQuery):
        """Handle skip comment"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Create review without comment
                self._create_review(call.message.chat.id, user, "")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "skip_comment")

    def _create_review(self, chat_id: int, user, comment: str):
        """Create review with rating and comment"""
        try:
            with get_db_session() as db:
                user_data = self.get_user_data(user.telegram_id)
                appointment_id = user_data.get('review_appointment_id')
                rating = user_data.get('review_rating')
                
                if not appointment_id or not rating:
                    self.send_message(chat_id, "Xatolik: ma'lumotlar topilmadi")
                    return
                
                appointment_service = AppointmentService(db)
                review_service = ReviewService(db)
                
                appointment = appointment_service.get_by_id(appointment_id)
                
                if not appointment:
                    self.send_message(chat_id, "Qabul topilmadi")
                    return
                
                # Create review
                review = review_service.create_review(
                    user_id=user.id,
                    dentist_id=appointment.dentist_id,
                    appointment_id=appointment_id,
                    rating=rating,
                    comment=comment if comment else None
                )
                
                if not review:
                    self.send_message(chat_id, "Sharhni saqlashda xatolik yuz berdi")
                    return
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Show success message
                success_text = texts.get_review_success_message()
                
                self.send_message(
                    chat_id=chat_id,
                    text=success_text,
                    reply_markup=self._get_review_success_keyboard(user.language)
                )
                
                # Clear user data and state
                self.clear_user_data(user.telegram_id)
                self.clear_user_state(user.telegram_id)
                
                self.log_user_action(
                    user.telegram_id, 
                    f"REVIEW_CREATED_{review.id}",
                    f"rating={rating}, appointment={appointment_id}"
                )

        except Exception as e:
            self.handle_error(e, user.telegram_id, "_create_review")

    def handle_view_dentist_reviews(self, call: types.CallbackQuery):
        """Handle view dentist reviews"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse dentist ID
                dentist_id = int(call.data.split('_')[1])  # reviews_123
                
                review_service = ReviewService(db)
                reviews = review_service.get_dentist_reviews(dentist_id)
                
                if not reviews:
                    if user.language == 'uz':
                        no_reviews_text = f"{Emojis.INFO} <b>Sharhlar mavjud emas</b>\n\nBu stomatolog uchun hali sharhlar yo'q."
                    else:
                        no_reviews_text = f"{Emojis.INFO} <b>Отзывов нет</b>\n\nДля этого стоматолога пока нет отзывов."
                    
                    self.edit_message(
                        chat_id=call.message.chat.id,
                        message_id=call.message.message_id,
                        text=no_reviews_text,
                        reply_markup=self._get_back_to_dentist_keyboard(dentist_id, user.language)
                    )
                    return
                
                # Build reviews text
                reviews_text = self._build_reviews_text(reviews, user.language)
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=reviews_text,
                    reply_markup=self._get_reviews_keyboard(dentist_id, len(reviews), user.language)
                )
                
                self.log_user_action(user.telegram_id, f"DENTIST_REVIEWS_VIEWED_{dentist_id}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "view_dentist_reviews")

    def _build_reviews_text(self, reviews: list, language: str) -> str:
        """Build reviews display text"""
        try:
            if language == 'uz':
                reviews_text = f"{Emojis.REVIEW} <b>Sharhlar ({len(reviews)})</b>\n\n"
            else:
                reviews_text = f"{Emojis.REVIEW} <b>Отзывы ({len(reviews)})</b>\n\n"
            
            # Show latest 5 reviews
            for i, review in enumerate(reviews[:5]):
                stars = "⭐" * review.rating + "☆" * (5 - review.rating)
                
                if review.is_anonymous:
                    author = "Anonim" if language == 'uz' else "Аноним"
                else:
                    author = review.user.first_name
                
                review_text = f"{i+1}. <b>{author}</b> - {stars}\n"
                
                if review.comment:
                    comment = review.comment[:150] + "..." if len(review.comment) > 150 else review.comment
                    review_text += f"   <i>'{comment}'</i>\n"
                
                # Add date
                date_text = review.created_at.strftime('%d.%m.%Y')
                review_text += f"   📅 {date_text}\n\n"
                
                reviews_text += review_text
            
            if len(reviews) > 5:
                if language == 'uz':
                    reviews_text += f"... va yana {len(reviews) - 5} ta sharh"
                else:
                    reviews_text += f"... и еще {len(reviews) - 5} отзывов"
            
            return reviews_text
            
        except Exception as e:
            return "Sharhlarni yuklashda xatolik"

    def _get_skip_comment_keyboard(self, appointment_id: int, language: str):
        """Get skip comment keyboard"""
        keyboard = types.InlineKeyboardMarkup()
        
        if language == 'uz':
            skip_btn = types.InlineKeyboardButton(
                "⏭ Sharhsiz tugatish",
                callback_data=f"skip_review_comment_{appointment_id}"
            )
        else:
            skip_btn = types.InlineKeyboardButton(
                "⏭ Завершить без комментария",
                callback_data=f"skip_review_comment_{appointment_id}"
            )
        
        keyboard.add(skip_btn)
        return keyboard

    def _get_review_success_keyboard(self, language: str):
        """Get keyboard after successful review"""
        keyboard = types.InlineKeyboardMarkup()
        
        if language == 'uz':
            appointments_btn = types.InlineKeyboardButton(
                f"{Emojis.APPOINTMENT} Qabullarim",
                callback_data="my_appointments"
            )
            search_btn = types.InlineKeyboardButton(
                f"{Emojis.SEARCH} Yangi qidiruv",
                callback_data="new_search"
            )
        else:
            appointments_btn = types.InlineKeyboardButton(
                f"{Emojis.APPOINTMENT} Мои записи",
                callback_data="my_appointments"
            )
            search_btn = types.InlineKeyboardButton(
                f"{Emojis.SEARCH} Новый поиск",
                callback_data="new_search"
            )
        
        keyboard.add(appointments_btn)
        keyboard.add(search_btn)
        return keyboard

    def _get_back_to_dentist_keyboard(self, dentist_id: int, language: str):
        """Get back to dentist keyboard"""
        keyboard = types.InlineKeyboardMarkup()
        
        if language == 'uz':
            back_btn = types.InlineKeyboardButton(
                "🔙 Stomatolog ma'lumotlari",
                callback_data=f"dentist_{dentist_id}"
            )
        else:
            back_btn = types.InlineKeyboardButton(
                "🔙 Информация о стоматологе",
                callback_data=f"dentist_{dentist_id}"
            )
        
        keyboard.add(back_btn)
        return keyboard

    def _get_reviews_keyboard(self, dentist_id: int, total_reviews: int, language: str):
        """Get reviews view keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            back_btn = types.InlineKeyboardButton(
                "🔙 Orqaga",
                callback_data=f"dentist_{dentist_id}"
            )
            book_btn = types.InlineKeyboardButton(
                f"{Emojis.APPOINTMENT} Yozilish",
                callback_data=f"book_{dentist_id}"
            )
        else:
            back_btn = types.InlineKeyboardButton(
                "🔙 Назад",
                callback_data=f"dentist_{dentist_id}"
            )
            book_btn = types.InlineKeyboardButton(
                f"{Emojis.APPOINTMENT} Записаться",
                callback_data=f"book_{dentist_id}"
            )
        
        keyboard.add(book_btn)
        keyboard.add(back_btn)
        
        return keyboard

# Review command
@bot.message_handler(commands=['review'])
def handle_review_command(message):
    handler = ReviewHandler()
    handler.handle_start_review(message)

# Review rating callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('review_rating_'))
def handle_review_rating_wrapper(call):
    handler = ReviewHandler()
    handler.handle_rating_selection(call)

# Review text input (state-based)
@bot.message_handler(func=lambda msg: msg.content_type == 'text' and 
                    ReviewHandler().check_user_state(msg.from_user.id, 'awaiting_review'))
def handle_review_text_wrapper(message):
    handler = ReviewHandler()
    handler.handle_review_text_input(message)

    # Start review process
@bot.callback_query_handler(func=lambda call: call.data.startswith('start_review_'))
def handle_start_review_wrapper(call):
    handler = ReviewHandler()
    handler.handle_start_review(call)

# Rating selection (1-5 stars)
@bot.callback_query_handler(func=lambda call: call.data.startswith('rate_') and call.data.split('_')[1].isdigit())
def handle_rating_selection_wrapper(call):
    handler = ReviewHandler()
    handler.handle_rating_selection(call)

# Review text input (state-based)
@bot.message_handler(func=lambda msg: msg.content_type == 'text' and 
                    ReviewHandler().check_user_state(msg.from_user.id, UserStateEnum.AWAITING_REVIEW.value))
def handle_review_text_input_wrapper(message):
    handler = ReviewHandler()
    handler.handle_review_text_input(message)

# Submit review
@bot.callback_query_handler(func=lambda call: call.data.startswith('submit_review_'))
def handle_submit_review_wrapper(call):
    handler = ReviewHandler()
    handler.handle_submit_review(call)