from telebot import types
from app.config.database import get_db_session
from app.presentation.handlers.base_handler import BaseHandler
from app.presentation.keyboards.user.dentist_keyboard import DentistKeyboard
from app.presentation.texts.uzbek.user_texts import UserTextsUz
from app.presentation.texts.russian.user_texts import UserTextsRu
from app.core.services.dentist_service import DentistService
from app.core.models.dentist import DentistTypeEnum, WorkingHoursEnum
from app.core.utils.enums import UserStateEnum
from app.core.utils.constants import CallbackPrefix, Emojis
from app.core.utils.helpers import calculate_distance, paginate_list
from app.config.bot_config import bot

class DentistSearchHandler(BaseHandler):
    def __init__(self):
        super().__init__()
        self.dentist_keyboard = DentistKeyboard()
        self.texts_uz = UserTextsUz()
        self.texts_ru = UserTextsRu()

    def handle_search_start(self, message: types.Message):
        """Start dentist search"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_message(message, db)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Check if user has location
                if not user.latitude or not user.longitude:
                    self.send_message(
                        chat_id=message.chat.id,
                        text="📍 Avval lokatsiyangizni belgilang",
                        reply_markup=self._get_location_keyboard(user.language)
                    )
                    return
                
                # Set search state
                self.set_user_state(user.telegram_id, UserStateEnum.SELECTING_DENTIST_TYPE.value)
                
                # Clear previous search data
                self.clear_user_data(user.telegram_id)
                
                # Send dentist type selection
                self.send_message(
                    chat_id=message.chat.id,
                    text=texts.get_dentist_type_selection_message(),
                    reply_markup=self.dentist_keyboard.get_dentist_type_keyboard(user.language)
                )
                
                self.log_user_action(user.telegram_id, "DENTIST_SEARCH_STARTED")

        except Exception as e:
            self.handle_error(e, message.from_user.id, "search_start")

    def handle_dentist_type_selection(self, call: types.CallbackQuery):
        """Handle dentist type selection"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse dentist type
                dentist_type = call.data.split('_')[1]  # dtype_all, dtype_men, etc.
                
                # Save selection to user data
                self.update_user_data(user.telegram_id, 'selected_dentist_type', dentist_type)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Show working hours selection
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_working_hours_selection_message(),
                    reply_markup=self.dentist_keyboard.get_working_hours_keyboard(user.language)
                )
                
                self.log_user_action(user.telegram_id, f"DENTIST_TYPE_SELECTED_{dentist_type.upper()}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "dentist_type_selection")

    def handle_working_hours_selection(self, call: types.CallbackQuery):
        """Handle working hours selection"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse working hours
                working_hours = call.data.split('_')[1]  # hours_all, hours_24_7, etc.
                
                # Save selection to user data
                self.update_user_data(user.telegram_id, 'selected_working_hours', working_hours)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Show search radius selection
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_search_radius_message(),
                    reply_markup=self.dentist_keyboard.get_search_radius_keyboard(user.language)
                )
                
                self.log_user_action(user.telegram_id, f"WORKING_HOURS_SELECTED_{working_hours.upper()}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "working_hours_selection")

    def handle_search_radius_selection(self, call: types.CallbackQuery):
        """Handle search radius selection and perform search"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse radius
                radius = int(call.data.split('_')[1])  # radius_5, radius_10, etc.
                
                # Get user's search preferences
                user_data = self.get_user_data(user.telegram_id)
                dentist_type = user_data.get('selected_dentist_type', 'all')
                working_hours = user_data.get('selected_working_hours', 'all')
                
                # Perform search
                dentist_service = DentistService(db)
                
                # Convert filter values
                dentist_type_enum = self._convert_dentist_type(dentist_type)
                working_hours_enum = self._convert_working_hours(working_hours)
                
                # Search dentists
                dentists = dentist_service.search_dentists(
                    region=user.region,
                    district=user.district,
                    specialization=dentist_type_enum,
                    working_hours=working_hours_enum,
                    latitude=user.latitude,
                    longitude=user.longitude,
                    radius_km=radius
                )
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                if not dentists:
                    self.edit_message(
                        chat_id=call.message.chat.id,
                        message_id=call.message.message_id,
                        text=texts.get_no_dentists_found_message(),
                        reply_markup=self.dentist_keyboard.get_search_again_keyboard(user.language)
                    )
                    return
                
                # Calculate distances and sort
                for dentist in dentists:
                    dentist.distance = calculate_distance(
                        user.latitude, user.longitude,
                        dentist.latitude, dentist.longitude
                    )
                
                dentists.sort(key=lambda d: d.distance)
                
                # Save results to cache
                self.update_user_data(user.telegram_id, 'search_results', [d.id for d in dentists])
                self.update_user_data(user.telegram_id, 'search_page', 0)
                
                # Show first page of results
                self._show_search_results(call.message.chat.id, call.message.message_id, user, dentists, 0)
                
                self.log_user_action(
                    user.telegram_id, 
                    f"SEARCH_COMPLETED_FOUND_{len(dentists)}",
                    f"radius={radius}, type={dentist_type}, hours={working_hours}"
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "search_radius_selection")

    def handle_dentist_selection(self, call: types.CallbackQuery):
        """Handle dentist selection for detailed view"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse dentist ID
                dentist_id = int(call.data.split('_')[1])  # dentist_123
                
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_id(dentist_id)
                
                if not dentist:
                    self.answer_callback_query(call.id, "Stomatolog topilmadi", show_alert=True)
                    return
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Calculate distance
                distance = calculate_distance(
                    user.latitude, user.longitude,
                    dentist.latitude, dentist.longitude
                )
                
                # Show detailed dentist info
                dentist_info = texts.get_dentist_info_message(
                    name=dentist.full_name,
                    specialization=dentist.get_specialization_display(),
                    experience=dentist.experience_years,
                    rating=dentist.rating,
                    review_count=dentist.review_count,
                    clinic=dentist.clinic_name,
                    address=dentist.clinic_address
                )
                
                dentist_info += f"\n📍 <b>Masofa:</b> {distance:.1f} km"
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=dentist_info,
                    reply_markup=self.dentist_keyboard.get_dentist_detail_keyboard(dentist_id, user.language)
                )
                
                self.log_user_action(user.telegram_id, f"DENTIST_VIEWED_{dentist_id}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "dentist_selection")

    def handle_search_pagination(self, call: types.CallbackQuery):
        """Handle search results pagination"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                # Parse page direction
                direction = call.data.split('_')[1]  # page_next or page_prev
                
                user_data = self.get_user_data(user.telegram_id)
                dentist_ids = user_data.get('search_results', [])
                current_page = user_data.get('search_page', 0)
                
                if not dentist_ids:
                    self.answer_callback_query(call.id, "Qidiruv natijalari topilmadi", show_alert=True)
                    return
                
                # Calculate new page
                if direction == 'next':
                    new_page = current_page + 1
                elif direction == 'prev':
                    new_page = max(0, current_page - 1)
                else:
                    new_page = current_page
                
                # Get dentists for the page
                dentist_service = DentistService(db)
                dentists = []
                for dentist_id in dentist_ids:
                    dentist = dentist_service.get_by_id(dentist_id)
                    if dentist:
                        dentists.append(dentist)
                
                # Update page in cache
                self.update_user_data(user.telegram_id, 'search_page', new_page)
                
                # Show results
                self._show_search_results(call.message.chat.id, call.message.message_id, user, dentists, new_page)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "search_pagination")

    def handle_back_to_search(self, call: types.CallbackQuery):
        """Handle back to search results"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                user_data = self.get_user_data(user.telegram_id)
                dentist_ids = user_data.get('search_results', [])
                current_page = user_data.get('search_page', 0)
                
                if not dentist_ids:
                    # Start new search
                    self.handle_search_start_callback(call)
                    return
                
                # Get dentists for current page
                dentist_service = DentistService(db)
                dentists = []
                for dentist_id in dentist_ids:
                    dentist = dentist_service.get_by_id(dentist_id)
                    if dentist:
                        dentists.append(dentist)
                
                # Show current search results
                self._show_search_results(call.message.chat.id, call.message.message_id, user, dentists, current_page)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "back_to_search")

    def handle_search_start_callback(self, call: types.CallbackQuery):
        """Handle search start from callback"""
        try:
            with get_db_session() as db:
                user = self.get_user_from_callback(call, db)
                
                texts = self.texts_uz if user.language == 'uz' else self.texts_ru
                
                # Clear previous search data
                self.clear_user_data(user.telegram_id)
                
                # Set search state
                self.set_user_state(user.telegram_id, UserStateEnum.SELECTING_DENTIST_TYPE.value)
                
                # Send dentist type selection
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=texts.get_dentist_type_selection_message(),
                    reply_markup=self.dentist_keyboard.get_dentist_type_keyboard(user.language)
                )
                
                self.log_user_action(user.telegram_id, "DENTIST_SEARCH_RESTARTED")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "search_start_callback")

    def _show_search_results(self, chat_id: int, message_id: int, user, dentists: list, page: int):
        """Show paginated search results"""
        try:
            texts = self.texts_uz if user.language == 'uz' else self.texts_ru
            
            # Paginate results
            per_page = 5
            paginated = paginate_list(dentists, page + 1, per_page)
            
            if not paginated['items']:
                self.edit_message(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=texts.get_no_dentists_found_message(),
                    reply_markup=self.dentist_keyboard.get_search_again_keyboard(user.language)
                )
                return
            
            # Build results text
            results_text = f"{Emojis.SEARCH} <b>Topilgan stomatologlar:</b>\n\n"
            
            for i, dentist in enumerate(paginated['items']):
                # Calculate distance if coordinates available
                distance = ""
                if user.latitude and user.longitude:
                    dist = calculate_distance(
                        user.latitude, user.longitude,
                        dentist.latitude, dentist.longitude
                    )
                    distance = f" • 📍 {dist:.1f} km"
                
                rating_stars = "⭐" * int(dentist.rating) if dentist.rating > 0 else "Yangi"
                
                results_text += (
                    f"{i + 1 + (page * per_page)}. <b>Dr. {dentist.full_name}</b>\n"
                    f"   {dentist.get_specialization_display()}\n"
                    f"   {rating_stars} ({dentist.review_count} sharh)\n"
                    f"   🏥 {dentist.clinic_name}{distance}\n\n"
                )
            
            # Add pagination info
            results_text += f"📄 Sahifa {page + 1}/{paginated['total_pages']} ({paginated['total']} ta natija)"
            
            # Show results with pagination keyboard
            self.edit_message(
                chat_id=chat_id,
                message_id=message_id,
                text=results_text,
                reply_markup=self.dentist_keyboard.get_search_results_keyboard(
                    dentists=paginated['items'],
                    page=page,
                    total_pages=paginated['total_pages'],
                    language=user.language
                )
            )
            
        except Exception as e:
            self.handle_error(e, user.telegram_id, "_show_search_results")

    def _convert_dentist_type(self, dentist_type: str) -> DentistTypeEnum:
        """Convert string to DentistTypeEnum"""
        mapping = {
            'all': DentistTypeEnum.ALL,
            'men': DentistTypeEnum.MEN,
            'women': DentistTypeEnum.WOMEN,
            'children': DentistTypeEnum.CHILDREN
        }
        return mapping.get(dentist_type, DentistTypeEnum.ALL)

    def _convert_working_hours(self, working_hours: str) -> WorkingHoursEnum:
        """Convert string to WorkingHoursEnum"""
        mapping = {
            'all': None,
            'regular': WorkingHoursEnum.REGULAR,
            '24_7': WorkingHoursEnum.FULL_TIME
        }
        return mapping.get(working_hours)

    def _get_location_keyboard(self, language: str):
        """Get location sharing keyboard"""
        keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
        
        if language == 'uz':
            location_btn = types.KeyboardButton("📍 Lokatsiyani ulashish", request_location=True)
        else:
            location_btn = types.KeyboardButton("📍 Поделиться локацией", request_location=True)
        
        keyboard.add(location_btn)
        return keyboard

# Main keyboard button handlers
@bot.message_handler(func=lambda message: message.text and "🔍" in message.text and ("🔍 Stomatolog qidirish" in message.text or "🔍 Поиск стоматолога" in message.text))
def handle_search_start_button(message):
    print("-----------------------------------------------------")
    print(message)
    print("-----------------------------------------------------")
    handler = DentistSearchHandler()
    handler.handle_search_start(message)

# Search command handler
@bot.message_handler(commands=['search'])
def handle_search_command(message):
    handler = DentistSearchHandler()
    handler.handle_search_start(message)

# Dentist type selection callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('dtype_'))
def handle_dentist_type_selection_wrapper(call):
    handler = DentistSearchHandler()
    handler.handle_dentist_type_selection(call)

# Working hours selection callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('hours_'))
def handle_working_hours_selection_wrapper(call):
    handler = DentistSearchHandler()
    handler.handle_working_hours_selection(call)

# Search radius selection callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('radius_'))
def handle_search_radius_selection_wrapper(call):
    handler = DentistSearchHandler()
    handler.handle_search_radius_selection(call)

# Individual dentist selection callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('dentist_') and call.data.split('_')[0] == 'dentist')
def handle_dentist_selection_wrapper(call):
    handler = DentistSearchHandler()
    handler.handle_dentist_selection(call)

# Pagination callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('page_'))
def handle_search_pagination_wrapper(call):
    handler = DentistSearchHandler()
    handler.handle_search_pagination(call)

# Back to search callbacks
@bot.callback_query_handler(func=lambda call: call.data == 'back_to_search')
def handle_back_to_search_wrapper(call):
    handler = DentistSearchHandler()
    handler.handle_back_to_search(call)

# Search again/restart callbacks
@bot.callback_query_handler(func=lambda call: call.data == 'search_again')
def handle_search_start_callback_wrapper(call):
    handler = DentistSearchHandler()
    handler.handle_search_start_callback(call)