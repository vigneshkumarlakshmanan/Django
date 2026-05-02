from rest_framework.decorators import api_view, permission_classes
from django.views.decorators.csrf import csrf_exempt
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from transaction.models import *
from Django.settings import *
from rest_framework import status
from transaction.tasks import test_task

@csrf_exempt
@permission_classes([AllowAny])
@api_view(['POST'])
def TransactionView(request):
    Transaction.objects.create()
    test_task.delay()   # runs async
    return Response({
        "title": get_env_variable("title"),
        "subtitle": get_env_variable("subtitle"),
        "details": get_env_variable("details")
    },status=status.HTTP_201_CREATED)