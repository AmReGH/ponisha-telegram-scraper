from django.core.management.base import BaseCommand
from ads.models import TelegramUser
import os

import requests

from dotenv import load_dotenv

load_dotenv()
TOKEN = os.environ["BOT_TOKEN"]
WELCOME_TEXT = (
    "سلام! خوش اومدی 👋\n\n"
    "اینجا آگهی‌های جدید پونیشا که به کارت می‌خورن برات فرستاده می‌شن.\n\n"
    "برای شروع، کلمه‌هایی که دنبالشون هستی رو بنویس و با ویرگول جدا کن.\n"
    "مثلاً: django, python, api"
)



def get_updates(offset):
    url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
    response = requests.get(url, params={"offset": offset, "timeout": 30}, timeout=40)
    response.raise_for_status()
    return response.json()["result"]


def send_text(chat_id, text):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    response = requests.post(url, data={"chat_id": chat_id, "text": text}, timeout=15)
    response.raise_for_status()



class Command(BaseCommand):
    def handle(self, *args, **options):
        offset = 0
        while True:
            for update in get_updates(offset):
                offset = update["update_id"] + 1
                message = update.get("message")
                if message:
                    if message.get("text") == "/start":
                        chat_id = message["chat"]["id"]
                        user, created = TelegramUser.objects.get_or_create(chat_id=chat_id)
                        user.state = TelegramUser.State.WANTED
                        user.save()
                        send_text(chat_id, WELCOME_TEXT)