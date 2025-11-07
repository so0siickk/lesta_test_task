import asyncio
import json
import typing as t

ItemsDict = t.Dict[str, int]
PlayerData = t.Dict[str, t.Any]


class Client:
    def __init__(self, host: str, port: int):
        self._host = host
        self._port = port
        self._reader: t.Optional[asyncio.StreamReader] = None
        self._writer: t.Optional[asyncio.StreamWriter] = None
        self._player_data: t.Optional[PlayerData] = None

    async def connect(self):
        """Подключается к серверу."""
        print(f"Connecting to {self._host}:{self._port}...")
        try:
            self._reader, self._writer = await asyncio.open_connection(
                self._host, self._port
            )
            print("Connected successfully!")
        except ConnectionRefusedError:
            print("Connection failed. Is the server running?")
            exit(1)

    async def close(self):
        """Закрывает соединение."""
        if self._writer:
            self._writer.close()
            await self._writer.wait_closed()
            print("Connection closed.")

    async def _send_request(
        self, command: str, payload: t.Optional[dict] = None
    ) -> dict:
        """Отправляет запрос на сервер и возвращает ответ."""
        if not self._writer or not self._reader:
            raise ConnectionError("Not connected to the server.")

        request = {"command": command, "payload": payload or {}}
        message = json.dumps(request) + "\n"

        self._writer.write(message.encode())
        await self._writer.drain()

        response_data = await self._reader.readline()
        if not response_data:
            print("Server closed the connection.")
            exit(1)

        return json.loads(response_data.decode().strip())

    async def run_login_state(self):
        """Состояние 'login': запрашивает никнейм и выполняет вход."""
        while True:
            nickname = input(
                "Enter your nickname to login or create an account: "
            ).strip()
            if not nickname:
                print("Nickname cannot be empty.")
                continue

            response = await self._send_request("login", {"nickname": nickname})
            if response.get("status") == "ok":
                self._player_data = response.get("data")
                print("\n--- Login successful! ---")
                print(f"Welcome, {self._player_data.get('nickname')}!")
                self._print_player_info()
                break
            else:
                print(f"Login failed: {response.get('error', 'Unknown error')}")

    async def run_game_state(self):
        """Состояние 'game_session': основной игровой цикл."""
        print("\n--- Game Menu ---")
        print(
            "Available commands: balance, items, my_items, buy <item>, sell <item>, logout"
        )

        while True:
            user_input = input("> ").strip().lower().split()
            if not user_input:
                continue

            command, *args = user_input

            if command == "logout":
                print("Logging out...")
                break

            elif command == "balance":
                self._print_player_info()

            elif command == "items":
                await self._show_all_items()

            elif command == "my_items":
                self._print_player_info()

            elif command == "buy" and args:
                item_name = args[0]
                await self._buy_item(item_name)

            elif command == "sell" and args:
                item_name = args[0]
                await self._sell_item(item_name)

            else:
                print(
                    "Unknown command. Available: balance, items, my_items, buy <item>, sell <item>, logout"
                )

    def _print_player_info(self):
        """Выводит информацию о кредитах и предметах игрока."""
        if not self._player_data:
            return
        print(f"Credits: {self._player_data.get('credits')}")
        items = self._player_data.get("items", {})
        if not items:
            print("Your inventory is empty.")
        else:
            print("Your items:")
            for name, quantity in items.items():
                print(f"  - {name}: {quantity}")

    async def _show_all_items(self):
        """Запрашивает и выводит список всех доступных предметов."""
        print("\n--- Available Items ---")
        response = await self._send_request("get_all_items")
        if response.get("status") == "ok":
            items = response.get("data", {}).get("items", [])
            for item in items:
                print(f"  - {item['name']} (price: {item['price']})")
        else:
            print(f"Error: {response.get('error')}")

    async def _buy_item(self, item_name: str):
        """Обрабатывает покупку предмета."""
        response = await self._send_request("buy", {"item_name": item_name})
        if response.get("status") == "success":
            print(f"Successfully bought {item_name}!")
            self._player_data["credits"] = response.get("credits")
            self._player_data["items"] = response.get("items")
            self._print_player_info()
        else:
            print(f"Failed to buy item: {response.get('error')}")

    async def _sell_item(self, item_name: str):
        """Обрабатывает продажу предмета."""
        response = await self._send_request("sell", {"item_name": item_name})
        if response.get("status") == "success":
            print(f"Successfully sold {item_name}!")
            self._player_data["credits"] = response.get("credits")
            self._player_data["items"] = response.get("items")
            self._print_player_info()
        else:
            print(f"Failed to sell item: {response.get('error')}")
