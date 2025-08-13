from django.contrib import admin

# Register your models here.
from .models import CustomUser

@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
	list_display = ("username", "pixels", "max_pixels", "is_staff", "is_superuser")
	search_fields = ("username",)
