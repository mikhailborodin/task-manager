from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from tasks.models import Task, TaskComment

User = get_user_model()


class TaskAPITestCase(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='owner', password='pass1234')
        self.other_user = User.objects.create_user(username='assignee', password='pass1234')
        self.client.force_authenticate(user=self.user)

    def test_create_task(self):
        payload = {
            'title': 'Build API',
            'description': 'Implement CRUD endpoints',
        }
        response = self.client.post(reverse('task-list'), payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['created_by']['id'], self.user.id)
        self.assertEqual(Task.objects.count(), 1)

    def test_assign_and_complete_task(self):
        task = Task.objects.create(title='Review PR', description='Check logic', created_by=self.user)

        assign_url = reverse('task-assign', args=[task.id])
        response = self.client.post(assign_url, {'assignee_id': self.other_user.id}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['assignee']['id'], self.other_user.id)
        task.refresh_from_db()
        self.assertTrue(task.assignee)
        self.assertEqual(task.status, Task.Status.IN_PROGRESS)

        complete_url = reverse('task-complete', args=[task.id])
        complete_response = self.client.post(complete_url, format='json')
        self.assertEqual(complete_response.status_code, status.HTTP_200_OK)
        task.refresh_from_db()
        self.assertTrue(task.is_completed)
        self.assertEqual(task.status, Task.Status.COMPLETED)

    def test_comment_on_task(self):
        task = Task.objects.create(title='Ship MVP', description='Soon', created_by=self.user)
        payload = {
            'task': task.id,
            'body': 'Make sure to add JWT auth.',
        }
        response = self.client.post(reverse('comment-list'), payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(TaskComment.objects.count(), 1)
        self.assertEqual(response.data['author']['id'], self.user.id)
        self.assertEqual(response.data['task'], task.id)
