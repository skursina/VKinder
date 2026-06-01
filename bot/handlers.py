from bot import commands
from bot.keyboards import KeyboardFactory
import logging

logger = logging.getLogger(__name__)


class MessageHandler:
    def __init__(self, search_service, favorite_service, blacklist_service,
                 photo_service, message_api, user_repository):
        self.search_service = search_service
        self.favorite_service = favorite_service
        self.blacklist_service = blacklist_service
        self.photo_service = photo_service
        self.message_api = message_api
        self.user_repository = user_repository

    def handle_message(self, user_id: int, text: str) -> None:
        normalized = text.strip().lower()
        try:
            if normalized in commands.START:
                self.handle_start(user_id)
            elif normalized in commands.SEARCH:
                self.handle_search(user_id)
            elif normalized in commands.NEXT:
                self.handle_next(user_id)
            elif normalized in commands.FAVORITE:
                self.handle_favorite(user_id)
            elif normalized in commands.FAVORITES:
                self.handle_favorites(user_id)
            elif normalized in commands.BLACKLIST:
                self.handle_blacklist(user_id)
            elif normalized in commands.HELP:
                self.handle_help(user_id)
            else:
                self.handle_unknown(user_id)
        except Exception as e:
            logger.error(f"Error in handling message for user {user_id}: {e}")
            self.message_api.send_message(user_id, "❌ Произошла ошибка. Попробуйте позже.")

    def handle_start(self, user_id: int) -> None:
        self.message_api.send_message(
            user_id,
            "Привет! Я VKinder, Нажми «Найти пару», чтобы начать поиск!",
            KeyboardFactory.main_menu(),
        )

    def handle_search(self, user_id: int) -> None:
        candidate, photos = self.search_service.find_candidate_for_user(user_id)
        text = f"{candidate.first_name} {candidate.last_name}\n{candidate.profile_url}"
        if candidate.age:
            text += f"\nВозраст: {candidate.age}"
        attachments = self.photo_service.build_attachments(photos)
        self.message_api.send_message(user_id, text, KeyboardFactory.candidate_menu(), attachments)

    def handle_help(self, user_id: int) -> None:
        self.message_api.send_message(
            user_id,
            "Команды: /search - найти пару, /next - следующий, /favorite - в избранное, /favorites - избранные, /blacklist - в чёрный список.",
            KeyboardFactory.main_menu(),
        )

    def handle_next(self, user_id: int) -> None:
        """Обработка команды 'следующий'"""
        try:
            # Сначала очищаем текущего кандидата
            self.user_repository.set_current_candidate(user_id, None)

            candidate, photos = self.search_service.find_next_candidate(user_id)
            text = f"{candidate.first_name} {candidate.last_name}\n{candidate.profile_url}"
            if candidate.age:
                text += f"\n🎂 Возраст: {candidate.age}"
            attachments = self.photo_service.build_attachments(photos)
            self.message_api.send_message(
                user_id,
                text,
                KeyboardFactory.candidate_menu(),
                attachments
            )
        except Exception as e:
            logger.error(f"Error in next for {user_id}: {e}")
            self.message_api.send_message(
                user_id,
                "❌ Кандидаты не найдены. Попробуйте позже.",
                KeyboardFactory.main_menu()
            )

    def handle_favorite(self, user_id: int) -> None:
        """Добавление в избранное"""
        if self.favorite_service.add_current_user_to_favorite(user_id):
            self.message_api.send_message(
                user_id,
                "✅ Добавлено в избранное!",
                KeyboardFactory.candidate_menu()
            )
        else:
            self.message_api.send_message(
                user_id,
                "❌ Не удалось добавить в избранное",
                KeyboardFactory.candidate_menu()
            )

    def handle_favorites(self, user_id: int) -> None:
        """Показать список избранных"""
        favorites = self.favorite_service.get_favorites(user_id)
        if not favorites:
            self.message_api.send_message(
                user_id,
                "⭐ У вас пока нет избранных",
                KeyboardFactory.main_menu()
            )
            return

        for fav in favorites[:5]:
            text = f"{fav.first_name} {fav.last_name}\nhttps://vk.com/id{fav.candidate_vk_id}"
            if fav.age:
                text += f"\n🎂 Возраст: {fav.age}"
            self.message_api.send_message(user_id, text)

        if len(favorites) > 5:
            self.message_api.send_message(
                user_id,
                f"📋 Всего в избранном: {len(favorites)} человек"
            )

    def handle_blacklist(self, user_id: int) -> None:
        """Добавление в чёрный список по команде пользователя"""
        if self.blacklist_service.add_current_to_blacklist(user_id):
            # Сначала отправляем сообщение о добавлении в ЧС
            self.message_api.send_message(
                user_id,
                "Пользователь добавлен в чёрный список.",
                KeyboardFactory.candidate_menu()
            )

            # Затем ищем и показываем следующего кандидата
            try:
                # Очищаем текущего кандидата
                self.user_repository.set_current_candidate(user_id, None)

                candidate, photos = self.search_service.find_next_candidate(user_id)
                text = f"{candidate.first_name} {candidate.last_name}\n{candidate.profile_url}"
                if candidate.age:
                    text += f"\n🎂 Возраст: {candidate.age}"
                attachments = self.photo_service.build_attachments(photos)
                self.message_api.send_message(
                    user_id,
                    text,
                    KeyboardFactory.candidate_menu(),
                    attachments
                )
            except Exception as e:
                logger.error(f"Error finding next candidate after blacklist for {user_id}: {e}")
                self.message_api.send_message(
                    user_id,
                    "❌ Кандидаты не найдены.",
                    KeyboardFactory.main_menu()
                )
        else:
            self.message_api.send_message(
                user_id,
                "❌ Не удалось добавить в чёрный список",
                KeyboardFactory.candidate_menu()
            )

    def handle_unknown(self, user_id: int) -> None:
        self.message_api.send_message(
            user_id,
            "Не понял команду. Нажмите кнопку или используйте /help.",
            KeyboardFactory.main_menu()
        )
