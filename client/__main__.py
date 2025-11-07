import asyncio

from .client import Client


SERVER_HOST = "127.0.0.1"
SERVER_PORT = 8888


async def main():
    """Основная асинхронная функция для запуска клиента."""
    client = Client(host=SERVER_HOST, port=SERVER_PORT)

    try:
        await client.connect()

        while True:
            await client.run_login_state()
            await client.run_game_state()
            print("\n--- You have been logged out ---")
            print("You can log in again with the same or a different account.")

    except asyncio.CancelledError:
        pass
    finally:
        print("\nClosing client.")
        await client.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nClient stopped by user.")
