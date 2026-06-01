from models.photo import Photo
from api.client import VKClient
import logging

logger = logging.getLogger(__name__)


class VKPhotoAPI:
    def __init__(self, client: VKClient):
        self.client = client

    def get_profile_photos(self, user_id: int) -> list[Photo]:
        """Получение всех фотографий пользователя из VK API"""
        try:
            # Используем photos.getAll для получения всех фото пользователя
            response = self.client.call_method(
                "photos.getAll",
                {
                    "owner_id": user_id,
                    "extended": 1,  # Получаем дополнительную информацию (лайки)
                    "count": 0  # максимум
                }
            )

            photos = []
            for item in response.get("items", []):
                photo = Photo(
                    owner_id=item["owner_id"],
                    photo_id=item["id"],
                    likes_count=item.get("likes", {}).get("count", 0)
                )
                photos.append(photo)

            # Сортируем по лайкам (от большего к меньшему)
            photos.sort(key=lambda x: x.likes_count, reverse=True)

            return photos

        except Exception as e:
            logger.error(f"Error getting photos for user {user_id}: {e}")
            return []