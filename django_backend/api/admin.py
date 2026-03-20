from django.contrib import admin
from .models import User, PredictionHistory, DataItem

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'tier', 'is_admin', 'is_staff')

@admin.register(PredictionHistory)
class PredictionHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'world', 'scenario', 'timestamp')
    list_filter = ('user', 'world')

@admin.register(DataItem)
class DataItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'status', 'owner', 'created_at')
