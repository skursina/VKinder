from database.models import ViewHistoryDB
from models.candidate import Candidate
from repositories.base import BaseRepository

class ViewHistoryRepository(BaseRepository):

    def add(self, user_vk_id: int, candidate: Candidate, session_id: str = 'default') -> None:
        """Добавление кандидата в историю просмотра"""
        
        record = ViewHistoryDB(
            user_vk_id=user_vk_id,
            candidate_vk_id=candidate.vk_id,
            session_id=session_id,
            first_name=candidate.first_name,
            last_name=candidate.last_name,
            profile_url=candidate.profile_url,
            age=candidate.age,
            city_id=candidate.city_id,
        )
        
        self.session.add(record)
        try:
            self.session.commit()
        except Exception:
            self.session.rollback()
    
    def is_in_history(self, user_vk_id: int, candidate_vk_id: int, session_id: str = 'default') -> bool:
        """Проверка, показывали ли уже этого кандидата"""

        return self.session.query(ViewHistoryDB).filter_by(
            user_vk_id=user_vk_id,
            candidate_vk_id=candidate_vk_id,
            session_id=session_id
        ).first() is not None
    
    def clear_session(self, user_vk_id: int, session_id: str = 'default') -> None:
        """Очистка истории для сессии"""

        self.session.query(ViewHistoryDB).filter_by(
            user_vk_id=user_vk_id,
            session_id=session_id
        ).delete()
        self.session.commit()

    def get_history_entry(self, user_vk_id: int, candidate_vk_id: int, session_id: str = 'default') -> ViewHistoryDB | None:
        """Получение записи из истории по кандидату"""
        return self.session.query(ViewHistoryDB).filter_by(
            user_vk_id=user_vk_id,
            candidate_vk_id=candidate_vk_id,
            session_id=session_id
        ).first()
