from server.database import Database


def test_get_or_create_player(db: Database):
    """Тестируем создание и получение игрока."""
    player_id_1, created_1 = db.get_or_create_player("test_user_1")
    assert created_1 is True
    assert player_id_1 is not None

    player_id_2, created_2 = db.get_or_create_player("test_user_1")
    assert created_2 is False
    assert player_id_1 == player_id_2


def test_update_and_get_player_data(db: Database):
    """Тестируем запись и чтение данных игрока."""
    player_id, _ = db.get_or_create_player("test_user_2")

    initial_credits = 500
    initial_items = {"sword": 1, "shield": 2}
    db.update_player_data(player_id, initial_credits, initial_items)

    credits, items = db.get_player_data(player_id)
    assert credits == initial_credits
    assert items == initial_items
