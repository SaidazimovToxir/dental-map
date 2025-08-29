from telebot import types
from app.core.models.admin import AdminRoleEnum
from app.core.utils.constants import Emojis

class AdminMainKeyboard:
    def get_main_keyboard(self, role: AdminRoleEnum, language: str = 'uz') -> types.ReplyKeyboardMarkup:
        """Get main admin keyboard based on role"""
        keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
        
        if language == 'uz':
            # Core management buttons (available to all admins)
            dentists_btn = types.KeyboardButton(f"{Emojis.DENTIST} Stomatologlar")
            appointments_btn = types.KeyboardButton(f"{Emojis.APPOINTMENT} Qabullar")
            users_btn = types.KeyboardButton(f"{Emojis.PROFILE} Foydalanuvchilar")
            reviews_btn = types.KeyboardButton(f"{Emojis.REVIEW} Sharhlar")
            
            # Add core buttons
            keyboard.add(dentists_btn, users_btn)
            keyboard.add(appointments_btn, reviews_btn)
            
            # Super admin exclusive buttons
            if role == AdminRoleEnum.SUPER_ADMIN:
                payments_btn = types.KeyboardButton(f"{Emojis.PAYMENT} To'lovlar")
                statistics_btn = types.KeyboardButton(f"📊 Statistika")
                broadcast_btn = types.KeyboardButton(f"📢 Xabar yuborish")
                settings_btn = types.KeyboardButton(f"{Emojis.SETTINGS} Sozlamalar")
                
                keyboard.add(payments_btn, statistics_btn)
                keyboard.add(broadcast_btn, settings_btn)
        
        else:  # Russian
            dentists_btn = types.KeyboardButton(f"{Emojis.DENTIST} Стоматологи")
            appointments_btn = types.KeyboardButton(f"{Emojis.APPOINTMENT} Записи")
            users_btn = types.KeyboardButton(f"{Emojis.PROFILE} Пользователи")
            reviews_btn = types.KeyboardButton(f"{Emojis.REVIEW} Отзывы")
            
            keyboard.add(dentists_btn, users_btn)
            keyboard.add(appointments_btn, reviews_btn)
            
            if role == AdminRoleEnum.SUPER_ADMIN:
                payments_btn = types.KeyboardButton(f"{Emojis.PAYMENT} Платежи")
                statistics_btn = types.KeyboardButton(f"📊 Статистика")
                broadcast_btn = types.KeyboardButton(f"📢 Рассылка")
                settings_btn = types.KeyboardButton(f"{Emojis.SETTINGS} Настройки")
                
                keyboard.add(payments_btn, statistics_btn)
                keyboard.add(broadcast_btn, settings_btn)
        
        return keyboard

    def get_dentist_management_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get dentist management keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            pending_btn = types.InlineKeyboardButton(
                f"{Emojis.PENDING} Kutilayotganlar",
                callback_data="admin_pending_dentists"
            )
            approved_btn = types.InlineKeyboardButton(
                f"{Emojis.CONFIRMED} Tasdiqlangan",
                callback_data="admin_approved_dentists"
            )
            search_btn = types.InlineKeyboardButton(
                f"{Emojis.SEARCH} Qidirish",
                callback_data="admin_search_dentist"
            )
            stats_btn = types.InlineKeyboardButton(
                f"📊 Statistika",
                callback_data="admin_dentist_stats"
            )
        else:
            pending_btn = types.InlineKeyboardButton(
                f"{Emojis.PENDING} Ожидающие",
                callback_data="admin_pending_dentists"
            )
            approved_btn = types.InlineKeyboardButton(
                f"{Emojis.CONFIRMED} Одобренные",
                callback_data="admin_approved_dentists"
            )
            search_btn = types.InlineKeyboardButton(
                f"{Emojis.SEARCH} Поиск",
                callback_data="admin_search_dentist"
            )
            stats_btn = types.InlineKeyboardButton(
                f"📊 Статистика",
                callback_data="admin_dentist_stats"
            )
        
        keyboard.add(pending_btn, approved_btn)
        keyboard.add(search_btn, stats_btn)
        
        return keyboard

    def get_user_management_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get user management keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            active_btn = types.InlineKeyboardButton(
                f"{Emojis.SUCCESS} Faol foydalanuvchilar",
                callback_data="admin_active_users"
            )
            search_btn = types.InlineKeyboardButton(
                f"{Emojis.SEARCH} Qidirish",
                callback_data="admin_search_user"
            )
            stats_btn = types.InlineKeyboardButton(
                f"📊 Statistika",
                callback_data="admin_user_stats"
            )
            export_btn = types.InlineKeyboardButton(
                f"📄 Eksport",
                callback_data="admin_export_users"
            )
        else:
            active_btn = types.InlineKeyboardButton(
                f"{Emojis.SUCCESS} Активные пользователи",
                callback_data="admin_active_users"
            )
            search_btn = types.InlineKeyboardButton(
                f"{Emojis.SEARCH} Поиск",
                callback_data="admin_search_user"
            )
            stats_btn = types.InlineKeyboardButton(
                f"📊 Статистика",
                callback_data="admin_user_stats"
            )
            export_btn = types.InlineKeyboardButton(
                f"📄 Экспорт",
                callback_data="admin_export_users"
            )
        
        keyboard.add(active_btn, search_btn)
        keyboard.add(stats_btn, export_btn)
        
        return keyboard

    def get_appointment_management_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get appointment management keyboard"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if language == 'uz':
            pending_btn = types.InlineKeyboardButton(
                f"{Emojis.PENDING} Kutilayotgan",
                callback_data="admin_pending_appointments"
            )
            today_btn = types.InlineKeyboardButton(
                f"📅 Bugungi",
                callback_data="admin_today_appointments"
            )
            search_btn = types.InlineKeyboardButton(
                f"{Emojis.SEARCH} Qidirish",
                callback_data="admin_search_appointment"
            )
            stats_btn = types.InlineKeyboardButton(
                f"📊 Statistika",
                callback_data="admin_appointment_stats"
            )
        else:
            pending_btn = types.InlineKeyboardButton(
                f"{Emojis.PENDING} Ожидающие",
                callback_data="admin_pending_appointments"
            )
            today_btn = types.InlineKeyboardButton(
                f"📅 Сегодняшние",
                callback_data="admin_today_appointments"
            )
            search_btn = types.InlineKeyboardButton(
                f"{Emojis.SEARCH} Поиск",
                callback_data="admin_search_appointment"
            )
            stats_btn = types.InlineKeyboardButton(
                f"📊 Статистика",
                callback_data="admin_appointment_stats"
            )
        
        keyboard.add(pending_btn, today_btn)
        keyboard.add(search_btn, stats_btn)
        
        return keyboard

    def get_help_keyboard(self, language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get help keyboard"""
        keyboard = types.InlineKeyboardMarkup()
        
        if language == 'uz':
            commands_btn = types.InlineKeyboardButton(
                f"📋 Buyruqlar ro'yxati",
                callback_data="admin_help_commands"
            )
            permissions_btn = types.InlineKeyboardButton(
                f"🔐 Ruxsatlar",
                callback_data="admin_help_permissions"
            )
        else:
            commands_btn = types.InlineKeyboardButton(
                f"📋 Список команд",
                callback_data="admin_help_commands"
            )
            permissions_btn = types.InlineKeyboardButton(
                f"🔐 Разрешения",
                callback_data="admin_help_permissions"
            )
        
        keyboard.add(commands_btn)
        keyboard.add(permissions_btn)
        
        return keyboard

    def get_dentist_action_keyboard(self, dentist_id: int, is_pending: bool = True, 
                                   language: str = 'uz') -> types.InlineKeyboardMarkup:
        """Get keyboard for dentist actions"""
        keyboard = types.InlineKeyboardMarkup(row_width=2)
        
        if is_pending:
            if language == 'uz':
                approve_btn = types.InlineKeyboardButton(
                    f"{Emojis.CONFIRMED} Tasdiqlash",
                    callback_data=f"admin_approve_{dentist_id}"
                )
                reject_btn = types.InlineKeyboardButton(
                    f"{Emojis.CANCELLED} Rad etish",
                    callback_data=f"admin_reject_{dentist_id}"
                )
            else:
                approve_btn = types.InlineKeyboardButton(
                    f"{Emojis.CONFIRMED} Одобрить",
                    callback_data=f"admin_approve_{dentist_id}"
                )
                reject_btn = types.InlineKeyboardButton(
                    f"{Emojis.CANCELLED} Отклонить",
                    callback_data=f"admin_reject_{dentist_id}"
                )
            
            keyboard.add(approve_btn, reject_btn)
        
        # Common actions
        if language == 'uz':
            edit_btn = types.InlineKeyboardButton(
                f"{Emojis.SETTINGS} Tahrirlash",
                callback_data=f"admin_edit_dentist_{dentist_id}"
            )
            view_btn = types.InlineKeyboardButton(
                f"{Emojis.INFO} Batafsil",
                callback_data=f"admin_view_dentist_{dentist_id}"
            )
        else:
            edit_btn = types.InlineKeyboardButton(
                f"{Emojis.SETTINGS} Редактировать",
                callback_data=f"admin_edit_dentist_{dentist_id}"
            )
            view_btn = types.InlineKeyboardButton(
                f"{Emojis.INFO} Подробно",
                callback_data=f"admin_view_dentist_{dentist_id}"
            )
        
        keyboard.add(edit_btn, view_btn)
        
        return keyboard