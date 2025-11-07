import sqlite3
import typing as t
from pathlib import Path

ItemsDict = t.Dict[str, int]
UserData = t.Tuple[str, int, str]


class Database:
    def __init__(self, db_path: str):
        """Инициализирует менеджер базы данных."""
        self._db_path = Path(db_path)
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._connection: t.Optional[sqlite3.Connection] = None

    def connect(self):
        """Подключается к базе данных."""
        self._connection = sqlite3.connect(self._db_path, isolation_level=None)

    def close(self):
        """Закрывает соединение с базой данных."""
        if self._connection:
            self._connection.close()
            self._connection.close()

    def _execute(self, query: str, params: t.Tuple = ()) -> sqlite3.Cursor:
        """Выполняет SQL-запрос."""
        if not self._connection:
            raise ConnectionError("Database connection is not established.")
        return self._connection.execute(query, params)

    def initialize(self):
        """Создает таблицы, если они не существуют."""
        self._execute("""
            CREATE TABLE IF NOT EXISTS players (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nickname TEXT UNIQUE NOT NULL,
                credits INTEGER NOT NULL
            );
        """)
        self._execute("""
            CREATE TABLE IF NOT EXISTS player_items (
                player_id INTEGER,
                item_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                FOREIGN KEY (player_id) REFERENCES players (id),
                PRIMARY KEY (player_id, item_name)
            );
        """)

    def get_or_create_player(self, nickname: str) -> t.Tuple[int, bool]:
        """
        Находит игрока по никнейму или создает нового.
        Возвращает (player_id, created), где created - True, если игрок был создан.
        """
        cursor = self._execute(
            "SELECT id FROM players WHERE nickname = ?;", (nickname,)
        )
        result = cursor.fetchone()

        if result:
            return result[0], False
        else:
            cursor = self._execute(
                "INSERT INTO players (nickname, credits) VALUES (?, ?);", (nickname, 0)
            )
            return cursor.lastrowid, True

    def get_player_data(self, player_id: int) -> t.Tuple[int, ItemsDict]:
        """Получает кредиты и предметы игрока."""
        cursor = self._execute(
            "SELECT credits FROM players WHERE id = ?;", (player_id,)
        )
        credits = cursor.fetchone()[0]

        cursor = self._execute(
            "SELECT item_name, quantity FROM player_items WHERE player_id = ?;",
            (player_id,),
        )
        items = {name: quantity for name, quantity in cursor.fetchall()}
        return credits, items

    def update_player_data(self, player_id: int, credits: int, items: ItemsDict):
        """Обновляет кредиты и предметы игрока."""
        self._execute(
            "UPDATE players SET credits = ? WHERE id = ?;", (credits, player_id)
        )

        self._execute("DELETE FROM player_items WHERE player_id = ?;", (player_id,))

        if items:
            items_data = [
                (player_id, name, quantity) for name, quantity in items.items()
            ]
            self._connection.executemany(
                "INSERT INTO player_items (player_id, item_name, quantity) VALUES (?, ?, ?);",
                items_data,
            )
