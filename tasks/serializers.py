from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Task, TaskComment

User = get_user_model()


class UserSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email')
        read_only_fields = fields


class TaskCommentSerializer(serializers.ModelSerializer):
    author = UserSummarySerializer(read_only=True)

    class Meta:
        model = TaskComment
        fields = (
            'id',
            'task',
            'author',
            'body',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'author', 'created_at', 'updated_at')


class TaskSerializer(serializers.ModelSerializer):
    created_by = UserSummarySerializer(read_only=True)
    assignee = UserSummarySerializer(read_only=True)
    assignee_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source='assignee',
        write_only=True,
        required=False,
        allow_null=True,
    )
    comments = TaskCommentSerializer(many=True, read_only=True)

    class Meta:
        model = Task
        fields = (
            'id',
            'title',
            'description',
            'status',
            'is_completed',
            'created_by',
            'assignee',
            'assignee_id',
            'created_at',
            'updated_at',
            'comments',
        )
        read_only_fields = (
            'id',
            'created_by',
            'created_at',
            'updated_at',
            'is_completed',
        )

    def update(self, instance, validated_data):
        status_value = validated_data.get('status')
        if status_value:
            instance.is_completed = status_value == Task.Status.COMPLETED
        return super().update(instance, validated_data)


class TaskAssignSerializer(serializers.Serializer):
    assignee_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        required=False,
        allow_null=True,
    )

    def validate(self, attrs):
        if 'assignee_id' not in attrs:
            raise serializers.ValidationError({'assignee_id': 'This field is required.'})
        return attrs

    def update_task(self, task: Task) -> Task:
        assignee = self.validated_data['assignee_id']
        task.assignee = assignee
        if assignee and task.status == Task.Status.OPEN:
            task.status = Task.Status.IN_PROGRESS
        if assignee is None and not task.is_completed:
            task.status = Task.Status.OPEN
        task.save(update_fields=['assignee', 'status', 'updated_at'])
        return task
