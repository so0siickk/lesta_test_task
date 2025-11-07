import asyncio
import json
import logging
import typing as t

from . import config
from . import logic
from .database import Database

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s"
)


class Server:
    def __init__(self, host: str, port: int, db_path: str):
        self._host = host
        self._port = port
        self._db = Database(db_path)
        self._game_logic: t.Optional[logic.GameLogic] = None

    async def start(self):
        """Инициализирует и запускает сервер."""
        self._db.connect()
        self._db.initialize()
        logging.info(f"Database initialized at {config.DB_NAME}")

        self._game_logic = logic.GameLogic(self._db)

        server = await asyncio.start_server(
            self.handle_connection, self._host, self._port
        )

        addrs = ", ".join(str(sock.getsockname()) for sock in server.sockets)
        logging.info(f"Server started, listening on {addrs}")

        async with server:
            await server.serve_forever()

    def close(self):
        """Корректно закрывает соединение с БД."""
        self._db.close()
        logging.info("Database connection closed.")

    async def handle_connection(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ):
        """Обрабатывает одно клиентское подключение."""
        addr = writer.get_extra_info("peername")
        logging.info(f"New connection from {addr}")

        session_state = {"player_id": None}

        try:
            while True:
                data = await reader.readline()
                if not data:
                    break

                message = data.decode().strip()
                logging.info(f"Received from {addr}: {message}")

                try:
                    request = json.loads(message)
                    response = self._dispatch_command(request, session_state)
                except (json.JSONDecodeError, ValueError) as e:
                    logging.warning(f"Could not parse request from {addr}: {e}")
                    response = {"error": f"Invalid request: {e}"}
                except Exception:
                    logging.exception(
                        f"An error occurred while processing command from {addr}:"
                    )
                    response = {"error": "An unexpected error occurred on the server."}

                response_data = (json.dumps(response) + "\n").encode()
                writer.write(response_data)
                await writer.drain()

        except asyncio.IncompleteReadError:
            logging.info(f"Connection from {addr} closed abruptly.")
        finally:
            logging.info(f"Closing connection from {addr}")
            writer.close()
            await writer.wait_closed()

    def _dispatch_command(self, request: dict, session_state: dict) -> dict:
        """Вызывает нужный метод логики на основе команды."""
        command = request.get("command")
        payload = request.get("payload")
        player_id = session_state.get("player_id")

        if command == "login":
            nickname = payload.get("nickname") if isinstance(payload, dict) else None
            if not nickname:
                return {"error": "Nickname not provided"}

            login_data = self._game_logic.login(nickname)
            session_state["player_id"] = login_data["player_id"]
            return {"status": "ok", "data": login_data}

        if player_id is None:
            return {"error": "Authentication required. Please log in first."}

        if command == "get_all_items":
            return {"status": "ok", "data": self._game_logic.get_all_items_info()}

        elif command == "get_my_info":
            return {"status": "ok", "data": self._game_logic.get_player_info(player_id)}

        elif command == "buy":
            item_name = payload.get("item_name") if isinstance(payload, dict) else None
            if not item_name:
                return {"error": "Item name not provided"}
            return self._game_logic.buy_item(player_id, item_name)

        elif command == "sell":
            item_name = payload.get("item_name") if isinstance(payload, dict) else None
            if not item_name:
                return {"error": "Item name not provided"}
            return self._game_logic.sell_item(player_id, item_name)

        else:
            return {"error": f"Unknown command: '{command}'"}
