from models.photo import Photo
from api.client import VKClient
import logging

logger = logging.getLogger(__name__)

class VKPhotoAPI:
    def __init__(self, client: VKClient):
        self.client = client

    def get_profile_photos(self, user_id: int) -> list[Photo]:
        """Получение фотографий профиля пользователя из VK API"""
        try:
            response = self.client.call_method(
                "photos.get", 
                {
                    "owner_id": user_id,
                    "album_id": "profile",
                    "extended": 1,
                    "photo_sizes": 1,
                    "count": 10
                })
            
            photos = []
            for item in response.get("items", []):
                # Создаём объект Photo с правильными атрибутами
                photo = Photo(
                    owner_id=item["owner_id"],
                    photo_id=item["id"],
                    likes_count=item["likes"].get("count", 0)
                )
                photos.append(photo)
            
            # Сортируем по количеству лайков
            photos.sort(key=lambda x: x.likes_count, reverse=True)
            return photos
            
        except Exception as e:
            logger.error(f"Error getting profile photos for user {user_id}: {e}")
            return []

