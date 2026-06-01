import logging

logger = logging.getLogger(__name__)


class BlacklistService:
    def __init__(self, blacklist_repository, favorite_repository,
                 user_repository, view_history_repository):
        self.blacklist_repository = blacklist_repository
        self.favorite_repository = favorite_repository
        self.user_repository = user_repository
        self.view_history_repository = view_history_repository

    def add_current_to_blacklist(self, user_vk_id: int, session_id: str = "default") -> bool:
        """Добавление текущего кандидата в чёрный список по команде пользователя"""

        user_db = self.user_repository.get_by_vk_id(user_vk_id)
        if not user_db or not user_db.current_candidate_vk_id:
            logger.warning(f"No current candidate for user {user_vk_id}")
            return False

        # Проверяем, не в чёрном ли уже списке
        if self.blacklist_repository.is_blacklisted(user_vk_id, user_db.current_candidate_vk_id):
            logger.info(f"Candidate {user_db.current_candidate_vk_id} already in blacklist")
            return True

        # Получаем данные кандидата из истории
        history = self.view_history_repository.get_history_entry(
            user_vk_id,
            user_db.current_candidate_vk_id,
            session_id
        )

        if history:
            self.blacklist_repository.add(
                user_vk_id=user_vk_id,
                candidate_vk_id=history.candidate_vk_id,
                first_name=history.first_name,
                last_name=history.last_name,
                profile_url=history.profile_url,
                age=history.age,
                city_id=history.city_id
            )
            logger.info(f"Added candidate {history.candidate_vk_id} to blacklist for user {user_vk_id}")
            return True

        logger.warning(f"Candidate {user_db.current_candidate_vk_id} not found in history")
        return False

    def get_blacklist(self, user_vk_id: int) -> list:
        """Получение чёрного списка пользователя"""
        return self.blacklist_repository.get_all_by_user(user_vk_id)

    def remove_from_blacklist(self, user_vk_id: int, candidate_vk_id: int) -> bool:
        """Удаление из чёрного списка"""
        return self.blacklist_repository.remove(user_vk_id, candidate_vk_id)
