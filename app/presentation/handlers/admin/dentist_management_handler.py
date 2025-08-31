from telebot import types
from app.config.database import get_db_session
from app.core.utils.decorators import require_admin_permission
from app.presentation.handlers.admin.auth_handler import AdminAuthHandler
from app.presentation.keyboards.admin.main_keyboard import AdminMainKeyboard
from app.presentation.texts.uzbek.admin_texts import AdminTextsUz
from app.core.services import DentistService, NotificationService
from app.core.models.dentist import DentistStatusEnum
from app.core.utils.constants import Emojis
from app.core.utils.helpers import format_datetime, paginate_list
from app.config.bot_config import bot

class DentistManagementHandler(AdminAuthHandler):
    def __init__(self):
        super().__init__()
        self.admin_keyboard = AdminMainKeyboard()
        self.texts = AdminTextsUz()

    @require_admin_permission('manage_dentists')
    def handle_dentist_management(self, message: types.Message):
        """Handle dentist management menu"""
        try:
            admin = self.get_admin_info(message.from_user.id)
            if not admin:
                return
            
            self.send_message(
                chat_id=message.chat.id,
                text=self.texts.get_dentist_management_message(),
                reply_markup=self.admin_keyboard.get_dentist_management_keyboard(admin.language)
            )

        except Exception as e:
            self.handle_error(e, message.from_user.id, "dentist_management")

    @require_admin_permission('manage_dentists')
    def handle_pending_dentists(self, call: types.CallbackQuery):
        """Handle pending dentists view"""
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            with get_db_session() as db:
                dentist_service = DentistService(db)
                pending_dentists = dentist_service.get_pending_dentists()
                
                if not pending_dentists:
                    self.edit_message(
                        chat_id=call.message.chat.id,
                        message_id=call.message.message_id,
                        text=self.texts.get_no_pending_dentists_message(),
                        reply_markup=self.admin_keyboard.get_dentist_management_keyboard(admin.language)
                    )
                    return
                
                # Show first pending dentist
                self._show_dentist_list(call.message.chat.id, call.message.message_id, 
                                      pending_dentists, 0, "pending", admin.language)
                
                self.log_user_action(admin.telegram_id, f"ADMIN_VIEWED_PENDING_DENTISTS_{len(pending_dentists)}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "pending_dentists")

    @require_admin_permission('manage_dentists')
    def handle_approved_dentists(self, call: types.CallbackQuery):
        """Handle approved dentists view"""
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            with get_db_session() as db:
                dentist_service = DentistService(db)
                approved_dentists = dentist_service.get_approved_dentists()
                
                self._show_dentist_list(call.message.chat.id, call.message.message_id,
                                      approved_dentists, 0, "approved", admin.language)

        except Exception as e:
            self.handle_error(e, call.from_user.id, "approved_dentists")

    @require_admin_permission('manage_dentists')
    def handle_view_dentist(self, call: types.CallbackQuery):
        """Handle view specific dentist"""
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            # Parse dentist ID
            dentist_id = int(call.data.split('_')[3])  # admin_view_dentist_123
            
            with get_db_session() as db:
                dentist_service = DentistService(db)
                dentist = dentist_service.get_by_id(dentist_id)
                
                if not dentist:
                    self.answer_callback_query(call.id, "Stomatolog topilmadi", show_alert=True)
                    return
                
                dentist_info = self._build_dentist_info(dentist)
                detail_text = self.texts.get_dentist_detail_message(dentist_info)
                
                is_pending = dentist.status == DentistStatusEnum.PENDING
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=detail_text,
                    reply_markup=self.admin_keyboard.get_dentist_action_keyboard(
                        dentist_id, is_pending, admin.language
                    )
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "view_dentist")

    @require_admin_permission('manage_dentists')
    def handle_approve_dentist(self, call: types.CallbackQuery):
        """Handle dentist approval"""
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            # Parse dentist ID
            dentist_id = int(call.data.split('_')[2])  # admin_approve_123
            
            with get_db_session() as db:
                dentist_service = DentistService(db)
                notification_service = NotificationService(db)
                
                # Approve dentist
                dentist = dentist_service.approve_dentist(dentist_id, admin.id)
                
                if not dentist:
                    self.answer_callback_query(call.id, "Xatolik yuz berdi", show_alert=True)
                    return
                
                # Send notification to dentist
                notification_service.create_dentist_approval(dentist_id, approved=True)
                
                # Update message
                success_text = self.texts.get_dentist_approved_message(dentist.full_name)
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=success_text,
                    reply_markup=self._get_back_to_pending_keyboard(admin.language)
                )
                
                self.log_user_action(admin.telegram_id, f"ADMIN_APPROVED_DENTIST_{dentist_id}")

        except Exception as e:
            self.handle_error(e, call.from_user.id, "approve_dentist")

    @require_admin_permission('manage_dentists')
    def handle_reject_dentist(self, call: types.CallbackQuery):
        """Handle dentist rejection"""
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            # Parse dentist ID
            dentist_id = int(call.data.split('_')[2])  # admin_reject_123
            
            # Ask for rejection reason
            self.update_user_data(admin.telegram_id, 'rejecting_dentist_id', dentist_id)
            
            self.edit_message(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text="❓ <b>Rad etish sababi</b>\n\nIltimos, stomatolog arizasini rad etish sababini yozing:",
                reply_markup=self._get_cancel_rejection_keyboard(dentist_id, admin.language)
            )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "reject_dentist")

    def handle_rejection_reason(self, message: types.Message):
        """Handle rejection reason input"""
        try:
            admin = self.get_admin_info(message.from_user.id)
            if not admin:
                return
            
            admin_data = self.get_user_data(admin.telegram_id)
            dentist_id = admin_data.get('rejecting_dentist_id')
            
            if not dentist_id:
                return
            
            reason = message.text.strip() if message.text else "Aniqlanmagan sabab"
            
            with get_db_session() as db:
                dentist_service = DentistService(db)
                notification_service = NotificationService(db)
                
                # Reject dentist
                dentist = dentist_service.reject_dentist(dentist_id, admin.id, reason)
                
                if not dentist:
                    self.send_message(message.chat.id, "Xatolik yuz berdi")
                    return
                
                # Send notification to dentist
                notification_service.create_dentist_approval(dentist_id, approved=False, reason=reason)
                
                # Clear admin data
                self.clear_user_data(admin.telegram_id)
                
                # Send success message
                success_text = self.texts.get_dentist_rejected_message(dentist.full_name)
                
                self.send_message(
                    chat_id=message.chat.id,
                    text=success_text,
                    reply_markup=self._get_back_to_pending_keyboard(admin.language)
                )
                
                self.log_user_action(admin.telegram_id, f"ADMIN_REJECTED_DENTIST_{dentist_id}")

        except Exception as e:
            self.handle_error(e, message.from_user.id, "rejection_reason")

    @require_admin_permission('view_statistics')
    def handle_dentist_statistics(self, call: types.CallbackQuery):
        """Handle dentist statistics"""
        try:
            admin = self.get_admin_info(call.from_user.id)
            if not admin:
                return
            
            with get_db_session() as db:
                dentist_service = DentistService(db)
                stats = dentist_service.get_dentist_statistics()
                
                stats_text = f"""📊 <b>Stomatolog statistikasi</b>

👥 <b>Umumiy:</b>
• Jami arizalar: {stats['total_dentists']}
• Tasdiqlangan: {stats['approved_dentists']}
• Kutilayotgan: {stats['pending_dentists']}
• Faol obuna: {stats['active_subscriptions']}

📈 <b>Ko'rsatkichlar:</b>
• Tasdiqlash darajasi: {stats['approval_rate']:.1f}%
• Faol stomatologlar: {stats['approved_dentists']}"""
                
                self.edit_message(
                    chat_id=call.message.chat.id,
                    message_id=call.message.message_id,
                    text=stats_text,
                    reply_markup=self._get_back_to_management_keyboard(admin.language)
                )

        except Exception as e:
            self.handle_error(e, call.from_user.id, "dentist_statistics")

    def _show_dentist_list(self, chat_id: int, message_id: int, dentists: list, 
                          page: int, list_type: str, language: str):
        """Show paginated dentist list"""
        try:
            per_page = 5
            paginated = paginate_list(dentists, page + 1, per_page)
            
            if list_type == "pending":
                list_text = self.texts.get_pending_dentists_message(len(dentists))
            else:
                list_text = f"✅ <b>Tasdiqlangan stomatologlar ({len(dentists)})</b>\n\n"
            
            for i, dentist in enumerate(paginated['items']):
                list_text += (
                    f"{i + 1 + (page * per_page)}. <b>Dr. {dentist.full_name}</b>\n"
                    f"   📞 {dentist.phone_number}\n"
                    f"   🏥 {dentist.clinic_name}\n"
                    f"   📍 {dentist.region}, {dentist.district}\n"
                    f"   📅 {format_datetime(dentist.created_at, 'short')}\n\n"
                )
            
            list_text += f"📄 Sahifa {page + 1}/{paginated['total_pages']}"
            
            keyboard = self._get_dentist_list_keyboard(
                paginated['items'], page, paginated['total_pages'], 
                list_type, language
            )
            
            self.edit_message(chat_id, message_id, list_text, keyboard)
            
        except Exception as e:
            self.handle_error(e, None, "_show_dentist_list")

    def _build_dentist_info(self, dentist) -> dict:
        """Build dentist info dictionary"""
        return {
            'name': dentist.full_name,
            'phone': dentist.phone_number,
            'specialization': dentist.get_specialization_display(),
            'experience': dentist.experience_years,
            'clinic_name': dentist.clinic_name,
            'clinic_address': dentist.clinic_address,
            'location': f"{dentist.region}, {dentist.district}",
            'status': dentist.status.value,
            'created_at': format_datetime(dentist.created_at),
            'bio': dentist.bio or "Ma'lumot yo'q"
        }

    def _get_dentist_list_keyboard(self, dentists: list, page: int, total_pages: int,
                                  list_type: str, language: str):
        """Get keyboard for dentist list"""
        keyboard = types.InlineKeyboardMarkup(row_width=1)
        
        # Add dentist buttons
        for dentist in dentists:
            btn_text = f"👨‍⚕️ Dr. {dentist.full_name}"
            if list_type == "pending":
                btn_text = f"🟡 {btn_text}"
            else:
                btn_text = f"🟢 {btn_text}"
            
            btn = types.InlineKeyboardButton(
                btn_text,
                callback_data=f"admin_view_dentist_{dentist.id}"
            )
            keyboard.add(btn)
        
        # Pagination
        if total_pages > 1:
            pagination_row = []
            if page > 0:
                pagination_row.append(types.InlineKeyboardButton("◀️", callback_data=f"dentist_page_prev_{list_type}"))
            pagination_row.append(types.InlineKeyboardButton(f"📄 {page+1}/{total_pages}", callback_data="noop"))
            if page < total_pages - 1:
                pagination_row.append(types.InlineKeyboardButton("▶️", callback_data=f"dentist_page_next_{list_type}"))
            keyboard.row(*pagination_row)
        
        # Back button
        back_btn = types.InlineKeyboardButton(
            "🔙 Orqaga",
            callback_data="admin_dentist_management"
        )
        keyboard.add(back_btn)
        
        return keyboard

    def _get_back_to_pending_keyboard(self, language: str):
        """Get back to pending dentists keyboard"""
        keyboard = types.InlineKeyboardMarkup()
        
        back_btn = types.InlineKeyboardButton(
            "🔙 Kutilayotganlarga qaytish",
            callback_data="admin_pending_dentists"
        )
        keyboard.add(back_btn)
        
        return keyboard

    def _get_back_to_management_keyboard(self, language: str):
        """Get back to dentist management keyboard"""
        keyboard = types.InlineKeyboardMarkup()
        
        back_btn = types.InlineKeyboardButton(
            "🔙 Boshqaruvga qaytish",
            callback_data="admin_dentist_management"
        )
        keyboard.add(back_btn)
        
        return keyboard

    def _get_cancel_rejection_keyboard(self, dentist_id: int, language: str):
        """Get cancel rejection keyboard"""
        keyboard = types.InlineKeyboardMarkup()
        
        cancel_btn = types.InlineKeyboardButton(
            "❌ Bekor qilish",
            callback_data=f"admin_view_dentist_{dentist_id}"
        )
        keyboard.add(cancel_btn)
        
        return keyboard

# Dentist management callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('admin_dentists_'))
def handle_dentist_management_wrapper(call):
    handler = DentistManagementHandler()
    handler.handle_dentist_management(call)

# Approve/reject dentist callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('approve_dentist_'))
def handle_approve_dentist_wrapper(call):
    handler = DentistManagementHandler()
    handler.handle_approve_dentist(call)

@bot.callback_query_handler(func=lambda call: call.data.startswith('reject_dentist_'))
def handle_reject_dentist_wrapper(call):
    handler = DentistManagementHandler()
    handler.handle_reject_dentist(call)

# View dentist callbacks
@bot.callback_query_handler(func=lambda call: call.data.startswith('view_dentist_'))
def handle_view_dentist_wrapper(call):
    handler = DentistManagementHandler()
    handler.handle_view_dentist(call)