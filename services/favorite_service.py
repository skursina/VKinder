from models.candidate import Candidate
from database.models import ViewHistoryDB
from repositories.favorite_repository import FavoriteRepository
from repositories.user_repository import UserRepository 
from repositories.history_repository import ViewHistoryRepository
import logging

logger = logging.getLogger(__name__)

class FavoriteService:
    def __init__(self, 
                 favorite_repository: FavoriteRepository, 
                 user_repository: UserRepository, 
                 view_history_repository: ViewHistoryRepository
                 ):
        
        self.favorite_repository = favorite_repository
        self.user_repository = user_repository
        self.view_history_repository = view_history_repository

    def add_current_user_to_favorite(self, user_vk_id: int, session_id: str = "default") -> bool:
        """Добавление текущего кандидата в избранное"""

        user_db = self.user_repository.get_by_vk_id(user_vk_id)
        if not user_db or not user_db.current_candidate_vk_id:
            logger.warning(f"No current candidate for user {user_vk_id}")
            return False
        
        # Получаем данные кандидата из истории
        history = self.view_history_repository.session.query(ViewHistoryDB).filter_by(
            user_vk_id=user_vk_id,
            candidate_vk_id=user_db.current_candidate_vk_id,
            session_id=session_id
        ).first()
        
        if not history:
            logger.warning(f"Candidate {user_db.current_candidate_vk_id} not found in history")
            return False
        
        candidate = Candidate(
            vk_id=history.candidate_vk_id,
            first_name=history.first_name,
            last_name=history.last_name,
            profile_url=history.profile_url,
            age=history.age,
            city_id=history.city_id
        )
        
        self.favorite_repository.add(user_vk_id, candidate)
        return True
    
    def get_favorites(self, user_vk_id: int) -> list:
        """Получение списка избранных"""
        return self.favorite_repository.get_all_by_user(user_vk_id)
    
    def is_favorite(self, user_vk_id: int, candidate_vk_id: int) -> bool:
        """Проверка, находится ли кандидат в избранном"""
        return self.favorite_repository.is_favorite(user_vk_id, candidate_vk_id)