from database.models import ViewHistoryDB
from models.candidate import Candidate
from repositories.blacklist_repository import BlacklistRepository
from repositories.favorite_repository import FavoriteRepository
from repositories.user_repository import UserRepository
from repositories.history_repository import ViewHistoryRepository
import logging

logger = logging.getLogger(__name__)

class BlacklistService:
    def __init__(self, blacklist_repository: BlacklistRepository, 
                 favorite_repository: FavoriteRepository, 
                 user_repository: UserRepository, 
                 view_history_repository: ViewHistoryRepository):
        self.blacklist_repository = blacklist_repository
        self.favorite_repository = favorite_repository  
        self.user_repository = user_repository
        self.view_history_repository = view_history_repository
    
    def add_current_to_blacklist(self, user_vk_id: int, session_id: str = "default") -> bool:
        """Добавление текущего кандидата в чёрный список"""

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
        
        # Удаляем из избранного, если был
        if self.favorite_repository.is_favorite(user_vk_id, user_db.current_candidate_vk_id):
            # Нужно добавить метод удаления из избранного
            pass
        
        # Очищаем текущего кандидата
        self.user_repository.set_current_candidate(user_vk_id, None)
        
        return True
    
    def get_blacklist(self, user_vk_id: int) -> list:
        """Получение чёрного списка пользователя"""
        return self.blacklist_repository.get_all_by_user(user_vk_id)