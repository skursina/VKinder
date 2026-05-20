from models.photo import Photo
from api.photo_api import VKPhotoAPI
import logging

logger = logging.getLogger(__name__)

class PhotoService:
    def __init__(self, photo_api: VKPhotoAPI):
        self.photo_api = photo_api
    
    def get_top_photos(self, user_id: int, limit: int = 3) -> list[Photo]:
        """Получение топ фотографий пользователя"""
        pass

    def build_attachments(self, photos: list[Photo]) -> list[str]:
        """Построение списка вложений для отправки в сообщениях"""
        pass