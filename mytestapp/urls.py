from django.urls import path
from .views import book , send

urlpatterns = [
    path("send/" , send , name="send") , 
    path("book/" , book , name="book")
]
