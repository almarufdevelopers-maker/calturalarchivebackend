from .models import SendMessage , BookACall
from .serializer import SendmessageSerializer , BookcallSerializer
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response


@api_view(["POST"])
def book(request):
    phone_number = request.data.get('phone_number')
    short_message = request.data.get("short_message")
    date_time = request.data.get("date_time")
    timestamp = request.data.get("timestamp")

    new_book= BookACall(
        phone_number=phone_number ,
        short_message = short_message ,
        date_time = date_time ,
        timestamp = timestamp
    )




    serializer = BookcallSerializer(new_book)

    return Response({
        "message":"successfully"
    })




@api_view(["POST"])
def send(request):
    contact = request.data.get("contact")
    message = request.data.get("message")

    new_message = SendMessage(
        contact = contact ,
        message = message
    )

    serializer = SendmessageSerializer(new_message)

    return Response({
        "message":"Sent"
    })
