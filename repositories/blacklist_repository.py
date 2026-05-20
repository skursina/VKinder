from repositories.base import BaseRepository
from database.models import BlacklistDB

class BlacklistRepository(BaseRepository):
    """Репозиторий для работы с чёрным списком"""

    def add(self, user_vk_id: int, candidate_vk_id: int, first_name: str = None, 
            last_name: str = None, profile_url: str = None, age: int = None, 
            city_id: int = None) -> None:
        """Добавление пользователя в чёрный список"""

        blacklist_entry = BlacklistDB(
            user_vk_id=user_vk_id,
            candidate_vk_id=candidate_vk_id,
            first_name=first_name,
            last_name=last_name,
            profile_url=profile_url,
            age=age,
            city_id=city_id
        )

        self.session.add(blacklist_entry)
        try:
            self.session.commit()
        except Exception:
            self.session.rollback()
    
    def is_blacklisted(self, user_vk_id: int, candidate_vk_id: int) -> bool:
        """Проверка, находится ли кандидат в чёрном списке"""

        return self.session.query(BlacklistDB).filter_by(
            user_vk_id=user_vk_id,
            candidate_vk_id=candidate_vk_id
        ).first() is not None
    
    def get_all_by_user(self, user_vk_id: int) -> list[BlacklistDB]:
        """Получение всех записей чёрного списка пользователя"""
        return self.session.query(BlacklistDB).filter_by(user_vk_id=user_vk_id).all()
    
    def remove(self, user_vk_id: int, candidate_vk_id: int) -> bool:
        """Удаление из чёрного списка"""
        entry = self.session.query(BlacklistDB).filter_by(
            user_vk_id=user_vk_id,
            candidate_vk_id=candidate_vk_id
        ).first()
        if entry:
            self.session.delete(entry)
            self.session.commit()
            return True
        return False