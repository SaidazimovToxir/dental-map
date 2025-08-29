"""
Base keyboard class for all keyboards
"""
from typing import List, Optional, Dict, Any
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardMarkup, KeyboardButton


class BaseKeyboard:
    """Base keyboard class with common functionality"""
    
    @staticmethod
    def create_inline_keyboard(buttons: List[List[Dict[str, Any]]]) -> InlineKeyboardMarkup:
        """
        Create inline keyboard from button configuration
        
        Args:
            buttons: List of button rows, each row is a list of button dicts
                    Each button dict should have: text, callback_data (optional), url (optional)
        
        Returns:
            InlineKeyboardMarkup object
        """
        keyboard = InlineKeyboardMarkup()
        
        for row in buttons:
            keyboard_row = []
            for button_config in row:
                text = button_config.get('text', '')
                callback_data = button_config.get('callback_data')
                url = button_config.get('url')
                
                if url:
                    keyboard_row.append(InlineKeyboardButton(text=text, url=url))
                elif callback_data:
                    keyboard_row.append(InlineKeyboardButton(text=text, callback_data=callback_data))
                else:
                    keyboard_row.append(InlineKeyboardButton(text=text))
            
            if keyboard_row:
                keyboard.add(*keyboard_row)
        
        return keyboard
    
    @staticmethod
    def create_reply_keyboard(
        buttons: List[List[str]], 
        resize_keyboard: bool = True,
        one_time_keyboard: bool = False,
        selective: bool = False
    ) -> ReplyKeyboardMarkup:
        """
        Create reply keyboard from button configuration
        
        Args:
            buttons: List of button rows, each row is a list of button texts
            resize_keyboard: Whether to resize keyboard
            one_time_keyboard: Whether to show keyboard once
            selective: Whether to show keyboard for specific users
        
        Returns:
            ReplyKeyboardMarkup object
        """
        keyboard = ReplyKeyboardMarkup(
            resize_keyboard=resize_keyboard,
            one_time_keyboard=one_time_keyboard,
            selective=selective
        )
        
        for row in buttons:
            keyboard_row = [KeyboardButton(text=text) for text in row]
            keyboard.add(*keyboard_row)
        
        return keyboard
    
    @staticmethod
    def create_single_button_inline(text: str, callback_data: str) -> InlineKeyboardMarkup:
        """
        Create inline keyboard with single button
        
        Args:
            text: Button text
            callback_data: Callback data
        
        Returns:
            InlineKeyboardMarkup object
        """
        return BaseKeyboard.create_inline_keyboard([[{
            'text': text,
            'callback_data': callback_data
        }]])
    
    @staticmethod
    def create_back_button(callback_data: str = "back") -> InlineKeyboardMarkup:
        """
        Create back button
        
        Args:
            callback_data: Callback data for back button
        
        Returns:
            InlineKeyboardMarkup with back button
        """
        return BaseKeyboard.create_single_button_inline("⬅️ Orqaga", callback_data)
    
    @staticmethod
    def create_cancel_button(callback_data: str = "cancel") -> InlineKeyboardMarkup:
        """
        Create cancel button
        
        Args:
            callback_data: Callback data for cancel button
        
        Returns:
            InlineKeyboardMarkup with cancel button
        """
        return BaseKeyboard.create_single_button_inline("❌ Bekor qilish", callback_data)
    
    @staticmethod
    def create_confirm_cancel_buttons(
        confirm_callback: str = "confirm",
        cancel_callback: str = "cancel"
    ) -> InlineKeyboardMarkup:
        """
        Create confirm and cancel buttons
        
        Args:
            confirm_callback: Callback data for confirm button
            cancel_callback: Callback data for cancel button
        
        Returns:
            InlineKeyboardMarkup with confirm and cancel buttons
        """
        return BaseKeyboard.create_inline_keyboard([
            [
                {'text': '✅ Tasdiqlash', 'callback_data': confirm_callback},
                {'text': '❌ Bekor qilish', 'callback_data': cancel_callback}
            ]
        ])
    
    @staticmethod
    def create_pagination_buttons(
        current_page: int,
        total_pages: int,
        base_callback: str,
        has_prev: bool = True,
        has_next: bool = True
    ) -> InlineKeyboardMarkup:
        """
        Create pagination buttons
        
        Args:
            current_page: Current page number
            total_pages: Total number of pages
            base_callback: Base callback data (page number will be appended)
            has_prev: Whether to show previous button
            has_next: Whether to show next button
        
        Returns:
            InlineKeyboardMarkup with pagination buttons
        """
        buttons = []
        
        if has_prev and current_page > 1:
            buttons.append({
                'text': '⬅️ Oldingi',
                'callback_data': f"{base_callback}:{current_page - 1}"
            })
        
        buttons.append({
            'text': f'{current_page}/{total_pages}',
            'callback_data': 'page_info'
        })
        
        if has_next and current_page < total_pages:
            buttons.append({
                'text': 'Keyingi ➡️',
                'callback_data': f"{base_callback}:{current_page + 1}"
            })
        
        return BaseKeyboard.create_inline_keyboard([buttons])
