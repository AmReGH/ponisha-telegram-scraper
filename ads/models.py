from django.db import models
from django.contrib import admin



class TelegramUser(models.Model):
    class State(models.TextChoices):
        WANTED = "wanted", "مورد نظر"
        EXCLUDED = "excluded", "ممنوع"
        IDLE = "idle", "بیکار"

    chat_id = models.BigIntegerField("شناسه گفتگو", unique=True)
    state = models.CharField("وضعیت", max_length=10, choices=State.choices, default=State.IDLE)
    is_active = models.BooleanField("فعال", default=True)
    created_at = models.DateTimeField("زمان پیوستن", auto_now_add=True)

    class Meta:
        verbose_name = "کاربر"
        verbose_name_plural = "کاربران"
        ordering = ["-is_active"]


    def __str__(self):
        return str(self.chat_id)

class Ad(models.Model):
    title = models.CharField("عنوان", max_length=300)
    ad_id = models.IntegerField("شناسه آگهی", unique=True)
    amount_min = models.BigIntegerField("حداقل بودجه", )
    amount_max = models.BigIntegerField("حداکثر بودجه", )
    skills = models.TextField("مهارت ها", blank=True, null=True)
    is_sent = models.BooleanField("ارسال شده", default=False)
    created_at = models.DateTimeField("زمان ثبت", auto_now_add=True)

    @admin.display(description="بودجه")
    def bodjeh(self):
        return f'{self.amount_min:,} - {self.amount_max:,}'

    class Meta:
        verbose_name = "آگهی"
        verbose_name_plural = "آگهی ها"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class SentAd(models.Model):
    user = models.ForeignKey(TelegramUser, on_delete=models.CASCADE, related_name="sent_ads", verbose_name="کاربر")
    ad = models.ForeignKey(Ad, on_delete=models.CASCADE, related_name="sent_to", verbose_name="آگهی")
    sent_at = models.DateTimeField("زمان ارسال", auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "ad"], name="unique_ad_per_user"),
        ]
        verbose_name = "آگهی ارسال‌شده"
        verbose_name_plural = "آگهی‌های ارسال‌شده"
        ordering = ["-sent_at"]

    def __str__(self):
        return f"{self.user} - {self.ad}"


class Keyword(models.Model):
    user = models.ForeignKey(TelegramUser, on_delete=models.CASCADE, related_name="keywords", verbose_name="کاربر")
    word = models.CharField("کلمه", max_length=100)
    is_excluded = models.BooleanField("ممنوع؟", default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["word", "user"], name="unique_word_per_user"),
        ]
        verbose_name = "کلمه"
        verbose_name_plural = "کلمات"
        ordering = ["-is_excluded"]

    def __str__(self):
        return self.word



