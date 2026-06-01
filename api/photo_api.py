from models.photo import Photo
from api.client import VKClient
import logging

logger = logging.getLogger(__name__)


class VKPhotoAPI:
    def __init__(self, client: VKClient):
        self.client = client

    def get_profile_photos(self, user_id: int) -> list[Photo]:
        """Получение всех фотографий пользователя из VK API (с пагинацией)"""
        all_photos = []
        offset = 0
        count = 200  # максимум за один запрос

        try:
            while True:
                response = self.client.call_method(
                    "photos.getAll",
                    {
                        "owner_id": user_id,
                        "extended": 1,  # Получаем дополнительную информацию (лайки)
                        "count": count,
                        "offset": offset
                    }
                )

                items = response.get("items", [])
                if not items:
                    break  # Больше нет фото

                for item in items:
                    photo = Photo(
                        owner_id=item["owner_id"],
                        photo_id=item["id"],
                        likes_count=item.get("likes", {}).get("count", 0)
                    )
                    all_photos.append(photo)

                # Если получили меньше, чем count — значит, это последние фото
                if len(items) < count:
                    break

                offset += count

            # Сортируем по лайкам (от большего к меньшему)
            all_photos.sort(key=lambda x: x.likes_count, reverse=True)

            return all_photos

        except Exception as e:
            logger.error(f"Error getting photos for user {user_id}: {e}")
            return []
