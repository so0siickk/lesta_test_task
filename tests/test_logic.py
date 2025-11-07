import pytest
from server.logic import GameLogic
from server.database import Database


@pytest.fixture
def game_logic(db: Database) -> GameLogic:
    """Фикстура для создания экземпляра игровой логики."""
    return GameLogic(db)


def test_login_new_player(game_logic: GameLogic):
    """Тест: при первом логине начисляются кредиты."""
    result = game_logic.login("new_player")

    assert result["nickname"] == "new_player"
    assert result["credits"] >= 100
    assert result["items"] == {}


def test_login_existing_player(game_logic: GameLogic, db: Database):
    """Тест: при повторном логине загружаются старые данные."""
    player_id, _ = db.get_or_create_player("old_player")
    db.update_player_data(player_id, 999, {"laser": 5})

    result = game_logic.login("old_player")

    assert result["nickname"] == "old_player"
    assert result["credits"] == 999
    assert result["items"] == {"laser": 5}


def test_buy_item_success(game_logic: GameLogic):
    """Тест успешной покупки."""
    login_data = game_logic.login("buyer")
    player_id = login_data["player_id"]

    game_logic._db.update_player_data(player_id, 1000, {})

    result = game_logic.buy_item(player_id, "scout_ship")

    assert result["status"] == "success"
    assert result["credits"] == 900
    assert result["items"] == {"scout_ship": 1}


def test_buy_item_not_enough_credits(game_logic: GameLogic):
    """Тест: покупка при нехватке кредитов."""
    login_data = game_logic.login("poor_buyer")
    player_id = login_data["player_id"]

    game_logic._db.update_player_data(player_id, 10, {})

    result = game_logic.buy_item(player_id, "scout_ship")

    assert "error" in result
    assert "Not enough credits" in result["error"]


def test_buy_non_existent_item(game_logic: GameLogic):
    """Тест: покупка несуществующего предмета."""
    login_data = game_logic.login("buyer")
    player_id = login_data["player_id"]

    result = game_logic.buy_item(player_id, "death_star")

    assert "error" in result
    assert "not found" in result["error"]


def test_sell_item_success(game_logic: GameLogic):
    """Тест: успешная продажа предмета."""
    login_data = game_logic.login("seller")
    player_id = login_data["player_id"]

    game_logic._db.update_player_data(player_id, 100, {"scout_ship": 1})

    result = game_logic.sell_item(player_id, "scout_ship")

    assert result["status"] == "success"
    assert result["credits"] == 200
    assert "scout_ship" not in result["items"]


def test_sell_item_not_owned(game_logic: GameLogic):
    """Тест: продажа предмета, которого нет у игрока."""
    login_data = game_logic.login("seller_wannabe")
    player_id = login_data["player_id"]

    game_logic._db.update_player_data(player_id, 100, {})

    result = game_logic.sell_item(player_id, "scout_ship")

    assert "error" in result
    assert "don't have item" in result["error"]


def test_getters(game_logic: GameLogic):
    """Тест: проверяем простые методы для получения информации."""
    all_items = game_logic.get_all_items_info()
    assert "items" in all_items
    assert len(all_items["items"]) > 0
    assert all_items["items"][0]["name"] == "scout_ship"

    login_data = game_logic.login("info_getter")
    player_id = login_data["player_id"]
    game_logic._db.update_player_data(player_id, 123, {"shield": 4})

    player_info = game_logic.get_player_info(player_id)
    assert player_info["credits"] == 123
    assert player_info["items"] == {"shield": 4}
