from dataclasses import dataclass

HOST = "0.0.0.0"
PORT = 8888

DB_NAME = "game_database.db"

INITIAL_CREDITS_RANGE = (100, 500)


@dataclass(frozen=True)
class Item:
    """Класс для представления игрового предмета."""

    name: str
    price: int


AVAILABLE_ITEMS = [
    Item(name="scout_ship", price=100),
    Item(name="freighter_ship", price=300),
    Item(name="battle_cruiser", price=1000),
    Item(name="basic_laser", price=50),
    Item(name="plasma_cannon", price=250),
    Item(name="shield_generator", price=150),
]

ITEMS_BY_NAME = {item.name: item for item in AVAILABLE_ITEMS}
DB_NAME = "data/game_database.db"
