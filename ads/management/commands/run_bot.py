import json
import os
import time

import requests
from bs4 import BeautifulSoup
from django.core.management.base import BaseCommand
from dotenv import load_dotenv

from ads.models import Ad, Keyword, SentAd, TelegramUser

load_dotenv()
TOKEN = os.environ["BOT_TOKEN"]
INTERVAL = 10 * 60


def skilldizine(text):
    text = text.replace(" ", "_")
    text = text.replace("(", "")
    return text.replace(")", "")


def normalize(text):
    # متن رو یه‌دست می‌کنه تا مقایسه‌ی کلمه‌ها دقیق‌تر بشه
    text = text.lower()
    text = text.replace(" ", "")
    return text.replace("\u200c", "")


def is_wanted(ad, user):
    # مشخص می‌کنه این آگهی به درد این کاربر می‌خوره یا نه
    excluded_words = Keyword.objects.filter(user=user, is_excluded=True).values_list("word", flat=True)
    wanted_words = Keyword.objects.filter(user=user, is_excluded=False).values_list("word", flat=True)

    skill_title = ""
    for skill in ad["skills"]:
        skill_title += skill["title"]
    text = normalize(ad["title"] + "---" + ad["description"] + "---" + skill_title)

    for excluded in excluded_words:
        if normalize(excluded) in text:
            return False
    for want in wanted_words:
        if normalize(want) in text:
            return True
    return False


def send_message(chat_id, text, link):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    keyboard = {"inline_keyboard": [[{"text": "مشاهده پروژه", "url": link}]]}
    data = {"chat_id": chat_id, "text": text, "reply_markup": json.dumps(keyboard)}
    response = requests.post(url, data=data, timeout=15)
    response.raise_for_status()


def get_ads():
    # آگهی‌های صفحه‌ی اول پونیشا
    url = "https://ponisha.ir/search/projects"
    response = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    script = soup.find("script", id="__NEXT_DATA__")
    if script is None:
        raise RuntimeError("__NEXT_DATA__ پیدا نشد.")

    data = json.loads(script.string)
    queries = data["props"]["pageProps"]["dehydratedState"]["queries"]
    for query in queries:
        if query["queryKey"][0] == "search" and query["queryKey"][1] == "projects":
            return query["state"]["data"]["data"]
    raise RuntimeError("کوئری پیدا نشد.")


class Command(BaseCommand):
    help = "ارسال آگهی‌های جدید پونیشا به کاربرها"

    def check_once(self):
        # فقط کاربرهایی که تنظیماتشون تموم شده
        users = TelegramUser.objects.filter(is_active=True, state=TelegramUser.State.IDLE)

        for ad in get_ads():
            skills_text = " #".join(skilldizine(skill["title"]) for skill in ad["skills"])
            ad_obj, created = Ad.objects.get_or_create(
                ad_id=ad["id"],
                defaults={
                    "title": ad["title"],
                    "amount_min": ad["amount_min"],
                    "amount_max": ad["amount_max"],
                    "skills": skills_text,
                },
            )
            line = "_" * 71
            message = (
                f'🖋️عنوان پروژه:\n {ad["title"]}\n\n'
                f'💰مبلغ پیشنهادی کارفرما:\n بین {ad["amount_min"]:,} تا {ad["amount_max"]:,} تومان\n\n\n'
                f'مهارت ها:\n#{skills_text}\n'
                f'{line}'
            )
            link = f'https://ponisha.ir/project/{ad["id"]}'

            for user in users:
                if not is_wanted(ad, user):
                    continue
                if SentAd.objects.filter(ad=ad_obj, user=user).exists():
                    continue
                try:
                    send_message(user.chat_id, message, link)
                except requests.RequestException as error:
                    # خطای یه کاربر نباید بقیه رو متوقف کنه
                    self.stdout.write(f"Send error for {user.chat_id}: {type(error).__name__}")
                    continue
                SentAd.objects.create(ad=ad_obj, user=user)
                self.stdout.write(f'{user.chat_id}: {ad["title"]}')
                time.sleep(3)

    def handle(self, *args, **options):
        self.stdout.write("ربات روشن شد")
        while True:
            try:
                self.check_once()
            except Exception as error:
                self.stdout.write(f"Error: {type(error).__name__}")
            time.sleep(INTERVAL)