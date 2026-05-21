from models.search_params import SearchParams
from models.candidate import Candidate
from models.user import User
from repositories.blacklist_repository import BlacklistRepository
from repositories.favorite_repository import FavoriteRepository
from repositories.user_repository import UserRepository
from repositories.history_repository import ViewHistoryRepository
from services.user_service import UserService
from services.photo_service import PhotoService
from api.user_api import VKUserAPI
from utils.age import calculate_age


class SearchService:
    def __init__(self, 
                 user_repository: UserRepository, 
                 blacklist_repository: BlacklistRepository, 
                 favorite_repository: FavoriteRepository, 
                 view_history_repository: ViewHistoryRepository, 
                 user_service: UserService, 
                 photo_service: PhotoService, 
                 user_api: VKUserAPI):
        
        self.user_service = user_service
        self.user_api = user_api
        self.photo_service = photo_service
        self.favorite_repository = favorite_repository
        self.blacklist_repository = blacklist_repository
        self.view_history_repository = view_history_repository
        self.user_repository = user_repository
    
    def build_search_params(self, user) -> SearchParams:
        age = calculate_age(user.birth_date)
        age_from = max((age or 30) - 5, 18)
        age_to = (age or 30) + 5
        if user.sex == 1:
            target_sex = 2  # Мужчины
        elif user.sex == 2:
            target_sex = 1  # Женщины
        else:
            target_sex = 0  # Любой
        
        return SearchParams(
            sex=target_sex,
            city_id=user.city_id,
            age_from=age_from,
            age_to=age_to,
            )

    def find_candidate_for_user(self, user_vk_id: int, session_id: str = "default") -> tuple:
        """Поиск кандидата для пользователя"""

        user = self.user_service.get_or_create_user(user_vk_id)
        search_params = self.build_search_params(user)
    
        # Проверяем, есть ли уже текущий кандидат
        user_db = self.user_repository.get_by_vk_id(user_vk_id)
        if user_db and user_db.current_candidate_vk_id:
            # Если есть, возвращаем его
            candidate = self.user_api.get_candidate_by_id(user_db.current_candidate_vk_id)
            if candidate:
                photos = self.photo_service.get_top_photos(candidate.vk_id)
                if photos:
                    return candidate, photos
    
        # Ищем нового кандидата
        for offset in range(0, 1000, search_params.count):
            search_params.offset = offset
            candidates = self.user_api.search_users(search_params)
        
            for candidate in candidates:
                # Проверяем избранное
                if self.favorite_repository.is_favorite(user_vk_id, candidate.vk_id):
                    continue
            
                # Проверяем чёрный список
                if self.blacklist_repository.is_blacklisted(user_vk_id, candidate.vk_id):
                    continue
            
                # Проверяем историю просмотров
                if self.view_history_repository.is_in_history(user_vk_id, candidate.vk_id, session_id):
                    continue
            
                # Проверяем, не является ли кандидат самим пользователем
                if candidate.vk_id == user_vk_id:
                    continue
            
                photos = self.photo_service.get_top_photos(candidate.vk_id)
                if not photos:
                    continue
            
                # Сохраняем в историю
                self.view_history_repository.add(user_vk_id, candidate, session_id)
                self.user_repository.set_current_candidate(user_vk_id, candidate.vk_id)
            
                return candidate, photos
    
        raise Exception("Подходящие кандидаты не найдены")
