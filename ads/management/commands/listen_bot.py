from django.core.management.base import BaseCommand

import os

import requests

from dotenv import load_dotenv

load_dotenv()
TOKEN = os.environ["BOT_TOKEN"]


def get_updates(offset):
    url = f"https://api.telegram.org/bot{TOKEN}/getUpdates"
    response = requests.get(url, params={"offset": offset, "timeout": 30}, timeout=40)
    response.raise_for_status()
    return response.json()["result"]


class Command(BaseCommand):
    def handle(self, *args, **options):
        offset = 0
        while True:
            for update in get_updates(offset):
                offset = update["update_id"] + 1
                message = update.get("message")
                if message:
                    self.stdout.write(str(message.get("text")))