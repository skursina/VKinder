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
        """Поиск кандидата для пользователя. Если есть сохранённый кандидат, возвращает его."""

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
        
        # Если сохранённого кандидата нет или у него нет фото, ищем нового
        return self.find_next_candidate(user_vk_id, session_id)

    def find_next_candidate(self, user_vk_id: int, session_id: str = "default") -> tuple:
        """Принудительный поиск нового кандидата, игнорируя сохранённого"""
        user = self.user_service.get_or_create_user(user_vk_id)
        search_params = self.build_search_params(user)
    
        # Сбрасываем текущего кандидата в базе данных
        self.user_repository.set_current_candidate(user_vk_id, None)
        
        # Ищем нового кандидата
        max_attempts = 10  # Максимальное количество попыток поиска
        for attempt in range(max_attempts):
            search_params.offset = attempt * search_params.count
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
            
                # Сохраняем в историю просмотров
                self.view_history_repository.add(user_vk_id, candidate, session_id)
                
                # Автоматически добавляем в чёрный список (чтобы не показывать при следующих запусках)
                if not self.blacklist_repository.is_blacklisted(user_vk_id, candidate.vk_id):
                    self.blacklist_repository.add(
                        user_vk_id=user_vk_id,
                        candidate_vk_id=candidate.vk_id,
                        first_name=candidate.first_name,
                        last_name=candidate.last_name,
                        profile_url=candidate.profile_url,
                        age=candidate.age,
                        city_id=candidate.city_id
                    )
                
                # Устанавливаем как текущего кандидата
                self.user_repository.set_current_candidate(user_vk_id, candidate.vk_id)
            
                return candidate, photos
    
        raise Exception("Подходящие кандидаты не найдены")
    
        # Ищем нового кандидата
        max_attempts = 10  # Максимальное количество попыток поиска
        for attempt in range(max_attempts):
            search_params.offset = attempt * search_params.count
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
            
                # Сохраняем в историю просмотров
                self.view_history_repository.add(user_vk_id, candidate, session_id)
                
                # Автоматически добавляем в чёрный список (чтобы не показывать при следующих запусках)
                if not self.blacklist_repository.is_blacklisted(user_vk_id, candidate.vk_id):
                    self.blacklist_repository.add(
                        user_vk_id=user_vk_id,
                        candidate_vk_id=candidate.vk_id,
                        first_name=candidate.first_name,
                        last_name=candidate.last_name,
                        profile_url=candidate.profile_url,
                        age=candidate.age,
                        city_id=candidate.city_id
                    )
                
                # Устанавливаем как текущего кандидата
                self.user_repository.set_current_candidate(user_vk_id, candidate.vk_id)
            
                return candidate, photos
    
        raise Exception("Подходящие кандидаты не найдены")
