from models.photo import Photo
from api.client import VKClient
import logging

logger = logging.getLogger(__name__)


class VKPhotoAPI:
    def __init__(self, client: VKClient):
        self.client = client

    def get_profile_photos(self, user_id: int) -> list[Photo]:
        """Получение фотографий пользователя из VK API"""
        try:
            response = self.client.call_method(
                "photos.get",
                {
                    "owner_id": user_id,
                    "album_id": "profile",  # Фото профиля
                    "extended": 1,  # Получаем дополнительную информацию (лайки)
                    "photo_sizes": 0,  # Не нужны все размеры
                    "count": 25  # Получаем до 25 фото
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