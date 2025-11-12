import asyncio
from aiogram import Bot

TOKEN = "8368245026:AAHpoHFzlK8w7feyv5ov5zpRVad9KQMC_nQ"  # твой токен

async def main():
    bot = Bot(token=TOKEN)
    await bot.delete_webhook()  # удаляем webhook
    print("Webhook удалён")
    await bot.close()

asyncio.run(main())