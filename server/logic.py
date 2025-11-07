import random
import typing as t

from . import config
from .database import Database

ErrorResponse = t.Dict[str, str]
SuccessResponse = t.Dict[str, t.Any]
Response = t.Union[ErrorResponse, SuccessResponse]


class GameLogic:
    def __init__(self, db: Database):
        """Инициализирует игровую логику с подключением к БД."""
        self._db = db

    def login(self, nickname: str) -> t.Dict[str, t.Any]:
        """
        Обрабатывает логин игрока.
        Если игрок новый, начисляет ему стартовые кредиты.
        """
        player_id, created = self._db.get_or_create_player(nickname)

        if created:
            initial_credits = random.randint(*config.INITIAL_CREDITS_RANGE)
            self._db.update_player_data(player_id, initial_credits, {})
            credits, items = initial_credits, {}
        else:
            credits, items = self._db.get_player_data(player_id)

        return {
            "player_id": player_id,
            "nickname": nickname,
            "credits": credits,
            "items": items,
        }

    def get_all_items_info(self) -> t.Dict[str, t.List[t.Dict]]:
        """Возвращает список всех доступных для покупки предметов."""
        items_list = [
            {"name": item.name, "price": item.price} for item in config.AVAILABLE_ITEMS
        ]
        return {"items": items_list}

    def get_player_info(self, player_id: int) -> t.Dict[str, t.Any]:
        """Возвращает текущие кредиты и предметы игрока."""
        credits, items = self._db.get_player_data(player_id)
        return {"credits": credits, "items": items}

    def buy_item(self, player_id: int, item_name: str) -> Response:
        """Обрабатывает покупку предмета игроком."""
        item_to_buy = config.ITEMS_BY_NAME.get(item_name)
        if not item_to_buy:
            return {"error": f"Item '{item_name}' not found."}

        credits, items = self._db.get_player_data(player_id)

        if credits < item_to_buy.price:
            return {"error": "Not enough credits."}

        new_credits = credits - item_to_buy.price
        items[item_name] = items.get(item_name, 0) + 1

        self._db.update_player_data(player_id, new_credits, items)
        return {
            "status": "success",
            "message": f"You bought {item_name}.",
            "credits": new_credits,
            "items": items,
        }

    def sell_item(self, player_id: int, item_name: str) -> Response:
        """Обрабатывает продажу предмета игроком."""
        item_to_sell = config.ITEMS_BY_NAME.get(item_name)
        if not item_to_sell:
            return {"error": f"Item '{item_name}' not found."}

        credits, items = self._db.get_player_data(player_id)

        if item_name not in items or items[item_name] == 0:
            return {"error": f"You don't have item '{item_name}' to sell."}

        new_credits = credits + item_to_sell.price
        items[item_name] -= 1
        if items[item_name] == 0:
            del items[item_name]

        self._db.update_player_data(player_id, new_credits, items)
        return {
            "status": "success",
            "message": f"You sold {item_name}.",
            "credits": new_credits,
            "items": items,
        }
