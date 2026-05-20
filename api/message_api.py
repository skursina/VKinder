# api/message_api.py - исправленная версия
import random
import time
from api.client import VKClient
import logging

logger = logging.getLogger(__name__)

class VKMessageAPI:
    def __init__(self, client: VKClient):
        self.client = client
        self._last_message_time = {}
    
    def send_message(self, peer_id: int, text: str, keyboard: str | None = None, 
                     attachments: list[str] | None = None) -> None:
        
        # Flood control: минимум 0.5 секунды между сообщениями одному пользователю
        now = time.time()
        last_time = self._last_message_time.get(peer_id, 0)
        time_since_last = now - last_time
        
        if time_since_last < 0.5:
            sleep_time = 0.5 - time_since_last
            time.sleep(sleep_time)
        
        params = {
            "peer_id": peer_id,
            "message": text,
            "random_id": random.randint(1, 2_000_000_000),
        }
        if keyboard:
            params["keyboard"] = keyboard
        if attachments:
            params["attachment"] = ",".join(attachments)
        
        try:
            self.client.call_method("messages.send", params)
            self._last_message_time[peer_id] = time.time()
        except Exception as e:
            logger.error(f"Failed to send message to {peer_id}: {e}")
            raise