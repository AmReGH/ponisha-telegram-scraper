from django.core.management.base import BaseCommand

from ads.models import Ad, Keyword

import json
import time
import os

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()
TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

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


def is_wanted(ad):
    # مشخص می‌کنه این آگهی به درد می‌خوره یا نه
    excluded_words = Keyword.objects.filter(is_excluded=True).values_list("word", flat=True)
    wanted_words = Keyword.objects.filter(is_excluded=False).values_list("word", flat=True)
    skill_title = ""
    for skill in ad["skills"]:
        skill_title += skill["title"]
    text = ad["title"] + "---" + ad["description"] + "---" + skill_title
    text = normalize(text)
    for excluded in excluded_words:
        if normalize(excluded) in text:
            return False
    for want in wanted_words:
        if normalize(want) in text:
            return True
    return False


def send_message(text, link):
    # پیام رو به تلگرام می‌فرسته
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    # دکمه‌ای که زیر پیام میاد، هر لیست داخلی یه ردیفه
    keyboard = {"inline_keyboard": [[{"text": "مشاهده پروژه", "url": link}]]}
    data = {
        "chat_id": CHAT_ID,
        "text": text,
        # تلگرام دکمه رو به شکل متن JSON می‌خواد
        "reply_markup": json.dumps(keyboard),
    }
    response = requests.post(url, data=data, timeout=15)
    response.raise_for_status()


def get_ads():
    # آگهی‌های صفحه‌ی اول پونیشا رو می‌گیره و به شکل لیست برمی‌گردونه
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
    help = "ارسال آگهی‌های جدید پونیشا به تلگرام"

    def check_once(self):
        for ad in get_ads():
            if is_wanted(ad):
                skills = []
                for skill in ad["skills"]:
                    skills.append(skilldizine(skill["title"]))
                skills_text = " #".join(skills)
                obj, created = Ad.objects.get_or_create(
                    ad_id=ad["id"],
                    defaults={
                        "title": ad["title"],
                        "amount_min": ad["amount_min"],
                        "amount_max": ad["amount_max"],
                        "skills": skills_text,
                    },
                )
                if not obj.is_sent:
                    line = "_" * 71
                    message = (
                        f'🖋️عنوان پروژه:\n {ad["title"]}\n\n'
                        f'💰مبلغ پیشنهادی کارفرما:\n بین {ad["amount_min"]:,} تا {ad["amount_max"]:,} تومان\n\n\n'
                        f'مهارت ها:\n#{skills_text}\n'
                        f'{line}'
                    )
                    link = f'https://ponisha.ir/project/{ad["id"]}'
                    send_message(message, link)
                    obj.is_sent = True
                    obj.save()
                    time.sleep(3)
                    self.stdout.write(ad["title"])

    def handle(self, *args, **options):
        self.stdout.write("ربات روشن شد")
        while True:
            try:
                self.check_once()
            except Exception as error:
                self.stdout.write(f"Error: {type(error).__name__}")
            time.sleep(INTERVAL)