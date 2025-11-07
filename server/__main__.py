import asyncio

from . import config
from .server import Server


async def main():
    """Основная асинхронная функция для запуска сервера."""
    server = Server(host=config.HOST, port=config.PORT, db_path=config.DB_NAME)

    try:
        await server.start()
    except asyncio.CancelledError:
        pass
    finally:
        print("\nServer is shutting down.")
        server.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServer stopped by user.")
