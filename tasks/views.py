from django.contrib.auth import get_user_model
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import Task, TaskComment
from .serializers import (
    TaskAssignSerializer,
    TaskCommentSerializer,
    TaskSerializer,
)

User = get_user_model()


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.select_related('created_by', 'assignee').prefetch_related('comments__author')
    serializer_class = TaskSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['post'], url_path='complete')
    def complete(self, request, pk=None):
        task = self.get_object()
        if task.is_completed:
            return Response({'detail': 'Task already completed.'}, status=status.HTTP_200_OK)
        task.mark_completed()
        return Response(self.get_serializer(task).data)

    @action(detail=True, methods=['post'], url_path='assign')
    def assign(self, request, pk=None):
        task = self.get_object()
        serializer = TaskAssignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated_task = serializer.update_task(task)
        return Response(self.get_serializer(updated_task).data)


class TaskCommentViewSet(viewsets.ModelViewSet):
    queryset = TaskComment.objects.select_related('author', 'task')
    serializer_class = TaskCommentSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        task_id = self.request.query_params.get('task')
        if task_id:
            queryset = queryset.filter(task_id=task_id)
        return queryset

    def perform_create(self, serializer):
        task = serializer.validated_data['task']
        if task.is_completed:
            raise ValidationError('Cannot comment on a completed task.')
        serializer.save(author=self.request.user)
