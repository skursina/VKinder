import time
from typing import Any, Optional


class SimpleCache:
    """
    Простая реализация кэша с временем жизни элементов
    """
    
    def __init__(self, default_timeout: int = 300):
        """
        Инициализация кэша
        
        Args:
            default_timeout: время жизни элемента по умолчанию в секундах (по умолчанию 5 минут)
        """
        self._cache = {}
        self.default_timeout = default_timeout
    
    def set(self, key: str, value: Any, timeout: Optional[int] = None) -> None:
        """
        Установить значение в кэш
        
        Args:
            key: ключ
            value: значение
            timeout: время жизни в секундах (если None, используется default_timeout)
        """
        expire_time = time.time() + (timeout or self.default_timeout)
        self._cache[key] = (value, expire_time)
    
    def get(self, key: str) -> Optional[Any]:
        """
        Получить значение из кэша
        
        Args:
            key: ключ
            
        Returns:
            Значение если оно существует и не истекло, иначе None
        """
        if key not in self._cache:
            return None
            
        value, expire_time = self._cache[key]
        if time.time() > expire_time:
            # Удаляем просроченный элемент
            del self._cache[key]
            return None
            
        return value
    
    def delete(self, key: str) -> None:
        """
        Удалить элемент из кэша
        
        Args:
            key: ключ
        """
        if key in self._cache:
            del self._cache[key]
    
    def clear(self) -> None:
        """Очистить весь кэш"""
        self._cache.clear()
    
    def cleanup(self) -> None:
        """Очистить все просроченные элементы"""
        current_time = time.time()
        expired_keys = [
            key for key, (value, expire_time) 
            in self._cache.items() 
            if current_time > expire_time
        ]
        
        for key in expired_keys:
            del self._cache[key]


# Глобальный экземпляр кэша
search_cache = SimpleCache(default_timeout=600)  # Кэш на 10 минут
photo_cache = SimpleCache(default_timeout=3600)  # Кэш на 1 час
user_cache = SimpleCache(default_timeout=1800)   # Кэш на 30 минут