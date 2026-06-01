from config.settings import settings
from utils.logging_config import setup_logging
import logging

from bot.handlers import MessageHandler
from bot.bot import VKBot
from database.db import get_session
from database.init_db import init_db
from repositories.blacklist_repository import BlacklistRepository
from repositories.favorite_repository import FavoriteRepository
from repositories.history_repository import ViewHistoryRepository
from repositories.user_repository import UserRepository
from services.blacklist_service import BlacklistService
from services.search_service import SearchService
from services.favorite_service import FavoriteService
from services.photo_service import PhotoService
from services.user_service import UserService
from api.client import VKClient
from api.message_api import VKMessageAPI
from api.photo_api import VKPhotoAPI
from api.user_api import VKUserAPI

logger = logging.getLogger(__name__)


def build_handler():
    # Создаём сессию БД для текущего запроса
    session = get_session()

    # Инициализируем клиентов VK API
    group_client = VKClient(settings.VK_GROUP_TOKEN, settings.VK_API_VERSION)
    user_client = VKClient(settings.VK_USER_TOKEN, settings.VK_API_VERSION)

    # Инициализируем API-клиенты
    user_api = VKUserAPI(user_client)
    photo_api = VKPhotoAPI(user_client)
    message_api = VKMessageAPI(group_client)

    # Инициализируем репозитории
    user_repository = UserRepository(session)
    favorite_repository = FavoriteRepository(session)
    blacklist_repository = BlacklistRepository(session)
    view_history_repository = ViewHistoryRepository(session)

    # Инициализируем сервисы
    favorite_service = FavoriteService(favorite_repository, user_repository, view_history_repository)
    blacklist_service = BlacklistService(blacklist_repository, favorite_repository, user_repository,
                                         view_history_repository)
    user_service = UserService(user_api, user_repository)
    photo_service = PhotoService(photo_api)
    search_service = SearchService(
        user_service=user_service,
        user_api=user_api,
        photo_service=photo_service,
        favorite_repository=favorite_repository,
        blacklist_repository=blacklist_repository,
        view_history_repository=view_history_repository,
        user_repository=user_repository,
    )

    # Создаём обработчик сообщений с user_repository
    handler = MessageHandler(
        search_service=search_service,
        favorite_service=favorite_service,
        blacklist_service=blacklist_service,
        photo_service=photo_service,
        message_api=message_api,
        user_repository=user_repository
    )

    logger.info("Message handler successfully built")
    return handler


def main() -> None:
    try:
        # Настройка логирования
        setup_logging()
        logger.info("Starting VKinder bot...")

        # Проверка настроек
        settings.validate()
        logger.info("Settings validated successfully")

        # Инициализация базы данных
        init_db()
        logger.info("Database initialized successfully")

        # Создание обработчика    
        handler = build_handler()

        # Запуск бота
        bot = VKBot(settings.VK_GROUP_TOKEN, settings.VK_GROUP_ID, handler)
        logger.info("Bot is ready to work!")
        bot.run()

    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        print(f"Ошибка конфигурации: {e}")
        print("Проверьте файл .env и убедитесь, что все переменные окружения установлены")

    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        print(f"Критическая ошибка: {e}")
        print("Проверьте подключение к базе данных и токены VK API")


if __name__ == "__main__":
    main()
