from models.user import User
from models.candidate import Candidate
from models.search_params import SearchParams
from api.client import VKClient

from utils.age import calculate_age, parse_vk_birth_date
from utils.city import extract_city_id

import logging

logger = logging.getLogger(__name__)

class VKUserAPI:
    def __init__(self, client: VKClient):
        self.client = client

    def get_user_info(self, user_id: int) -> User:
        response = self.client.call_method(
            "users.get", 
            {
                "user_ids": user_id, 
                "fields": "bdate,sex,city,country"})
        item = response[0]

        return User(
            vk_id=item["id"],
            first_name=item["first_name"],
            last_name=item["last_name"],
            birth_date=parse_vk_birth_date(item.get("bdate")),
            sex=item.get("sex"),
            city_id=extract_city_id(item.get("city"))
        )

    def search_users(self, params: SearchParams) -> list[Candidate]:
        load_data = {
            "sex": params.sex,
            "age_from": params.age_from,
            "age_to": params.age_to,
            "count": params.count,
            "offset": params.offset,
#            "fields": "city,bdate,relation,is_closed",
            "fields": "bdate,is_closed",
            "status": 6,
            "has_photo": 1,
        }
        
        if params.city_id:
            load_data["city"] = params.city_id
        
        response = self.client.call_method("users.search", load_data)
        result = []
        for item in response.get("items", []):
            if item.get("is_closed"):
                continue
            birth_date = parse_vk_birth_date(item.get("bdate"))
            
            result.append(
                Candidate(
                    vk_id=item["id"],
                    first_name=item["first_name"],
                    last_name=item["last_name"],
                    age=calculate_age(birth_date),
                    city_id=extract_city_id(item.get("city")),
                    profile_url=f"https://vk.com/id{item['id']}"
                )
            )
            
        return result
    
    def get_candidate_by_id(self, user_id: int) -> Candidate | None:
        try:
            response = self.client.call_method(
                "users.get", 
                {
                    "user_ids": user_id, 
                    "fields": "city,bdate,relation,is_closed"
                    })
            
            if not response:
                return None
            
            item = response[0]
            birth_date = parse_vk_birth_date(item.get("bdate"))

            city_data = item.get("city")
            city_id = city_data.get("id") if city_data else None

            return Candidate(
                vk_id=item["id"],
                first_name=item["first_name"],
                last_name=item["last_name"],
                age=calculate_age(birth_date),
                city_id=city_id,
                profile_url=f"https://vk.com/id{item['id']}"
                )
        
        except Exception as e:
            logger.error(f"Error getting candidate by ID: {e}")
            return None
    
