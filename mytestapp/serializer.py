from .models import SendMessage ,BookACall
from rest_framework import serializers


class SendmessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = SendMessage
        fields =["id" , "contact" , "message" , "timestamp"]


class BookcallSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookACall 
        fields = ["id" , "phone_number" , "date_time" , "short_message","timestamp"]