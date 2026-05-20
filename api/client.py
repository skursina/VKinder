# api/client.py - продвинутая версия
import logging
import requests
import time
from collections import deque
import threading

logger = logging.getLogger(__name__)

class VKClient:
    API_URL = "https://api.vk.com/method/"
    
    def __init__(self, token: str, api_version: str):
        self.token = token
        self.api_version = api_version
        self.request_times = deque()
        self._lock = threading.Lock()  # Для потокобезопасности
        self.max_retries = 3
    
    def _wait_if_needed(self):
        """Принудительное соблюдение 3 RPS с потокобезопасностью"""
        with self._lock:
            now = time.time()
            
            # Очищаем старые записи (старше 1 секунды)
            while self.request_times and self.request_times[0] < now - 1:
                self.request_times.popleft()
            
            # Если уже сделано 3 запроса за последнюю секунду
            if len(self.request_times) >= 3:
                # Считаем сколько нужно ждать
                oldest = self.request_times[0]
                wait_time = 1 - (now - oldest)
                if wait_time > 0:
                    time.sleep(wait_time + 0.05)  # Добавляем 50ms запаса
                    # После ожидания обновляем время
                    now = time.time()
                    # Очищаем снова
                    while self.request_times and self.request_times[0] < now - 1:
                        self.request_times.popleft()
            
            # Регистрируем текущий запрос
            self.request_times.append(time.time())

    def call_method(self, method: str, params: dict) -> dict:
        # Применяем rate limiting
        self._wait_if_needed()
        
        payload = params.copy() if params else {}
        payload.update({"access_token": self.token, "v": self.api_version})
        
        for attempt in range(self.max_retries):
            try:
                response = requests.get(f"{self.API_URL}{method}", params=payload, timeout=15)
                response.raise_for_status()
                data = response.json()
                
                if "error" in data:
                    error_code = data["error"].get("error_code")
                    error_msg = data["error"].get("error_msg", "VK API error")
                    logger.error(f"VK API error {error_code}: {error_msg}")
                    
                    # Специальная обработка для rate limit
                    if error_code == 6:  # Too many requests
                        wait_time = 2 ** attempt  # Exponential backoff
                        logger.warning(f"Rate limit detected, retrying in {wait_time}s (attempt {attempt + 1}/{self.max_retries})")
                        time.sleep(wait_time)
                        continue

                    # Обработка flood control (ошибка 9)
                    if error_code == 9:
                        # Flood control требует более длительной паузы
                        wait_time = 1 + (2 ** attempt)  # 1, 3, 5 секунд
                        logger.warning(f"Flood control, waiting {wait_time}s before retry")
                        time.sleep(wait_time)
                        continue

                    # Другие ошибки не требуют повтора
                    raise Exception(f"VK API error: {error_msg}")
                
                return data.get("response", {})
                
            except requests.exceptions.Timeout:
                logger.error(f"Timeout for method {method} (attempt {attempt + 1})")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                raise
                
            except requests.exceptions.RequestException as e:
                logger.error(f"Request error for {method}: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)
                    continue
                raise
        
        return {}