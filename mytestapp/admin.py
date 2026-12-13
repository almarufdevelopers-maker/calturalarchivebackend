from django.contrib.admin import ModelAdmin
from django.contrib import admin
from .models import SendMessage , BookACall
from .serializer import SendMessage , BookcallSerializer

@admin.register(BookACall)
class BookAdmin(admin.ModelAdmin):
    list_display = ("id" , "phone_number" , "date_time" , "short_message" , "timestamp")
    search_fields = ["timestamp" , ""]

@admin.register(SendMessage)
class SendAdmin(admin.ModelAdmin):
    list_display = ("id" , "contact","message" , "timestamp")
    search_fields = ["id" , ""]

