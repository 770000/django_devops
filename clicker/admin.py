from django.contrib import admin

from .models import ClickScore


@admin.register(ClickScore)
class ClickScoreAdmin(admin.ModelAdmin):
    list_display = ("user", "score", "updated_at")
    search_fields = ("user__username",)
