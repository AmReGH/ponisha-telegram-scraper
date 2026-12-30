from django.contrib import admin
from .models import Ad, Keyword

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
    list_display = ["word", "is_excluded"]
    list_editable = ["is_excluded"]
    list_filter = ["is_excluded"]
    search_fields = ["word"]
    list_per_page = 20