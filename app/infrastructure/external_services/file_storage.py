import os
import uuid
from pathlib import Path
from typing import Optional, Tuple
from PIL import Image
import requests
from app.config.settings import settings
from app.core.utils.constants import FileTypes, Limits
from app.core.utils.exceptions import FileUploadException, InvalidFileFormatException, FileSizeExceededException
from app.core.utils.logger import get_logger

logger = get_logger(__name__)


class FileStorageService:
    def __init__(self):
        self.upload_dir = Path(settings.file_storage.upload_dir)
        self.max_file_size = settings.file_storage.max_file_size
        self.allowed_extensions = settings.file_storage.allowed_extensions
        self._ensure_directories()

    def _ensure_directories(self):
        directories = [
            self.upload_dir / 'profiles',
            self.upload_dir / 'documents',
            self.upload_dir / 'temp'
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)

    def save_profile_photo(self, telegram_file_path: str, user_id: int, user_type: str = 'user') -> str:
        try:
            file_content = self._download_telegram_file(telegram_file_path)
            
            if len(file_content) > Limits.MAX_PHOTO_SIZE:
                raise FileSizeExceededException(f"File size exceeds {Limits.MAX_PHOTO_SIZE} bytes")

            filename = f"{user_type}_{user_id}_{uuid.uuid4().hex[:8]}.jpg"
            file_path = self.upload_dir / 'profiles' / filename
            
            # Process and save image
            image = Image.open(file_content)
            
            # Resize if too large
            if image.width > 800 or image.height > 800:
                image.thumbnail((800, 800), Image.Resampling.LANCZOS)
            
            # Convert to RGB if needed
            if image.mode in ('RGBA', 'P'):
                background = Image.new('RGB', image.size, (255, 255, 255))
                if image.mode == 'P':
                    image = image.convert('RGBA')
                background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
                image = background
            
            # Save with optimization
            image.save(file_path, 'JPEG', quality=85, optimize=True)
            
            logger.info(f"Profile photo saved: {filename}")
            return str(file_path.relative_to(self.upload_dir))
            
        except Exception as e:
            logger.error(f"Failed to save profile photo: {e}")
            raise FileUploadException(f"Failed to save profile photo: {str(e)}")

    def save_document(self, telegram_file_path: str, user_id: int, file_extension: str = 'pdf') -> str:
        try:
            file_content = self._download_telegram_file(telegram_file_path)
            
            if len(file_content) > Limits.MAX_DOCUMENT_SIZE:
                raise FileSizeExceededException(f"File size exceeds {Limits.MAX_DOCUMENT_SIZE} bytes")

            if file_extension.lower() not in FileTypes.DOCUMENTS:
                raise InvalidFileFormatException(f"File type {file_extension} not allowed")

            filename = f"doc_{user_id}_{uuid.uuid4().hex[:8]}.{file_extension}"
            file_path = self.upload_dir / 'documents' / filename
            
            with open(file_path, 'wb') as f:
                f.write(file_content)
            
            logger.info(f"Document saved: {filename}")
            return str(file_path.relative_to(self.upload_dir))
            
        except Exception as e:
            logger.error(f"Failed to save document: {e}")
            raise FileUploadException(f"Failed to save document: {str(e)}")

    def get_file_url(self, file_path: str) -> str:
        full_path = self.upload_dir / file_path
        if full_path.exists():
            return f"/files/{file_path}"
        return None

    def delete_file(self, file_path: str) -> bool:
        try:
            full_path = self.upload_dir / file_path
            if full_path.exists():
                full_path.unlink()
                logger.info(f"File deleted: {file_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete file {file_path}: {e}")
            return False

    def get_file_info(self, file_path: str) -> Optional[dict]:
        try:
            full_path = self.upload_dir / file_path
            if not full_path.exists():
                return None
            
            stat = full_path.stat()
            return {
                'size': stat.st_size,
                'created': stat.st_ctime,
                'modified': stat.st_mtime,
                'extension': full_path.suffix.lower(),
                'name': full_path.name
            }
        except Exception as e:
            logger.error(f"Failed to get file info for {file_path}: {e}")
            return None

    def cleanup_temp_files(self, max_age_hours: int = 24):
        try:
            temp_dir = self.upload_dir / 'temp'
            current_time = time.time()
            
            for file_path in temp_dir.iterdir():
                if file_path.is_file():
                    file_age = current_time - file_path.stat().st_mtime
                    if file_age > (max_age_hours * 3600):
                        file_path.unlink()
                        logger.info(f"Cleaned up temp file: {file_path.name}")
                        
        except Exception as e:
            logger.error(f"Failed to cleanup temp files: {e}")

    def _download_telegram_file(self, file_path: str) -> bytes:
        try:
            bot_token = settings.telegram.bot_token
            url = f"https://api.telegram.org/file/bot{bot_token}/{file_path}"
            
            response = requests.get(url, timeout=30)
            response.raise_for_status()
            
            return response.content
            
        except requests.RequestException as e:
            logger.error(f"Failed to download Telegram file: {e}")
            raise FileUploadException(f"Failed to download file from Telegram: {str(e)}")

    def _validate_file_extension(self, filename: str, allowed_extensions: list) -> bool:
        if not filename:
            return False
        
        extension = Path(filename).suffix.lower().lstrip('.')
        return extension in [ext.lower() for ext in allowed_extensions]

    def _get_file_size_mb(self, file_content: bytes) -> float:
        return len(file_content) / (1024 * 1024)

    def create_thumbnail(self, image_path: str, size: Tuple[int, int] = (150, 150)) -> str:
        try:
            full_path = self.upload_dir / image_path
            if not full_path.exists():
                raise FileNotFoundError(f"Image not found: {image_path}")
            
            with Image.open(full_path) as image:
                image.thumbnail(size, Image.Resampling.LANCZOS)
                
                # Create thumbnail filename
                thumb_name = f"thumb_{full_path.stem}.jpg"
                thumb_path = full_path.parent / thumb_name
                
                # Save thumbnail
                if image.mode in ('RGBA', 'P'):
                    background = Image.new('RGB', image.size, (255, 255, 255))
                    if image.mode == 'P':
                        image = image.convert('RGBA')
                    background.paste(image, mask=image.split()[-1] if image.mode == 'RGBA' else None)
                    image = background
                
                image.save(thumb_path, 'JPEG', quality=80)
                
                return str(thumb_path.relative_to(self.upload_dir))
                
        except Exception as e:
            logger.error(f"Failed to create thumbnail: {e}")
            raise FileUploadException(f"Failed to create thumbnail: {str(e)}")


file_storage = FileStorageService()