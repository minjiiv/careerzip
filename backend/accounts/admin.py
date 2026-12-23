from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import StoredItem, User

admin.site.register(User, UserAdmin)


@admin.register(StoredItem)
class StoredItemAdmin(admin.ModelAdmin):
    list_display = ("user", "key", "updated_at")
    search_fields = ("user__username", "key")
