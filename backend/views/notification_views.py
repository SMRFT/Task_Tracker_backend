from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from backend.models import Notification
from backend.serializers import NotificationSerializer

@api_view(['GET', 'POST'])
def notification_list(request):
    if request.method == 'GET':
        queryset = Notification.objects.all()
        employee_id = request.query_params.get('employeeId')
        if employee_id is not None:
            queryset = queryset.filter(employeeId=employee_id)
        serializer = NotificationSerializer(queryset, many=True)
        return Response(serializer.data)
    elif request.method == 'POST':
        serializer = NotificationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'DELETE'])
def notification_detail(request, pk):
    try:
        notification = Notification.objects.get(pk=pk)
    except Notification.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = NotificationSerializer(notification)
        return Response(serializer.data)
    elif request.method == 'PUT':
        serializer = NotificationSerializer(notification, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'DELETE':
        notification.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
