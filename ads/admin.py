from django.contrib import admin
from .models import Ad, Keyword, TelegramUser, SentAd

admin.site.site_header = "مدیریت ربات"
admin.site.site_title = "ربات پونیشا اسکرپر"
admin.site.index_title = "پنل مدیریت"

@admin.register(Ad)
class AdAdmin(admin.ModelAdmin):
    list_display = ["title", "ad_id", "bodjeh", "created_at", "is_sent"]
    list_editable = ["is_sent"]
    list_filter = ["is_sent"]
    search_fields = ["title", "ad_id"]
    list_per_page = 20
    date_hierarchy = "created_at"
    save_on_top = True


@admin.register(Keyword)
class KeywordAdmin(admin.ModelAdmin):
    list_display = ["word", "user", "is_excluded"]
    list_editable = ["is_excluded"]
    list_filter = ["is_excluded", "user"]
    search_fields = ["word", "user__chat_id"]
    list_select_related = ["user"]
    list_per_page = 20


@admin.register(TelegramUser)
class TelegramUserAdmin(admin.ModelAdmin):
    list_display = ["chat_id", "is_active", "created_at"]
    list_editable = ["is_active"]
    list_filter = ["is_active"]
    search_fields = ["chat_id", "is_active"]
    list_per_page = 20
    date_hierarchy = "created_at"

@admin.register(SentAd)
class SentAdAdmin(admin.ModelAdmin):
    list_display = ["user", "ad", "sent_at"]
    list_select_related = ["user", "ad"]