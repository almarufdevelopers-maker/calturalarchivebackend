from django.db import models


class BookACall(models.Model):
    phone_number= models.CharField(max_length=20)
    date_time = models.DateTimeField()
    short_message = models.CharField(max_length=200 , null=True)
    timestamp = models.DateTimeField(auto_now_add=True)


class SendMessage(models.Model):
    contact = models.CharField(max_length=120)
    message = models.CharField(max_length=500)
    timestamp = models.DateTimeField(auto_now_add=True)
