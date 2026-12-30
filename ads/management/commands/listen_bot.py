from django.core.management.base import BaseCommand
from ads.models import TelegramUser, Keyword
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
ASK_EXCLUDED_TEXT = (
    "ذخیره شد ✅\n\n"
    "حالا کلمه‌هایی رو بنویس که نمی‌خوای آگهی‌هاشون رو ببینی.\n"
    "مثلاً: وردپرس, wordpress"
)
DONE_TEXT =(
    "کلمات فیلتر ذخیره شدند.\n"
    "برای تغییر کلمه‌ها دوباره /start رو بزن."
)
EMPTY_WORDS_TEXT = (
    "کلمه‌ای پیدا نکردم. کلمه‌ها رو بنویس و با ویرگول جدا کن.\n"
    "ایموجی قابل قبول نیست."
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

def parse_words(text):
    words = []
    text = text.replace("،", ",")
    for part in text.split(","):
        word = part.strip().lower()
        # فقط کلمه‌ای قبوله که حداقل یه حرف یا عدد داشته باشه
        if any(ch.isalnum() for ch in word):
            words.append(word)
    return words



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
                        user.keywords.all().delete()
                        user.state = TelegramUser.State.WANTED
                        user.save()
                        send_text(chat_id, WELCOME_TEXT)

                    else:
                        chat_id = message["chat"]["id"]
                        user = TelegramUser.objects.filter(chat_id=chat_id).first()
                        if user and user.state == TelegramUser.State.WANTED:
                            words = parse_words(message.get("text", ""))
                            if words:
                                for word in words:
                                    Keyword.objects.get_or_create(user=user, word=word)
                                user.state = TelegramUser.State.EXCLUDED
                                user.save()
                                send_text(chat_id, ASK_EXCLUDED_TEXT)
                            else:
                                send_text(chat_id, EMPTY_WORDS_TEXT)
                        elif user and user.state == TelegramUser.State.EXCLUDED:
                            words = parse_words(message.get("text", ""))
                            if words:
                                for word in words:
                                    Keyword.objects.update_or_create(user=user, word=word, defaults={"is_excluded":True})
                                user.state = TelegramUser.State.IDLE
                                user.save()
                                send_text(chat_id, DONE_TEXT)
                            else:
                                send_text(chat_id, EMPTY_WORDS_TEXT)