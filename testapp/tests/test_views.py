from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Todo
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)  # Authenticate user for tests requiring authentication
        self.todo1 = Todo.objects.create(title='Todo 1', done=False)
        self.todo2 = Todo.objects.create(title='Todo 2', done=True)


    def test_todo_list_get(self):
        url = reverse('todo-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_todo_list_post_valid_data(self):
        url = reverse('todo-list')
        data = {'title': 'New Todo'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.count(), 3)
        self.assertEqual(Todo.objects.get(pk=response.data['id']).title, 'New Todo')

    def test_todo_list_post_invalid_data(self):
        url = reverse('todo-list')
        data = {}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)

    def test_todo_detail_get(self):
        url = reverse('todo-detail', kwargs={'pk': self.todo1.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Todo 1')

    def test_todo_detail_put_valid_data(self):
        url = reverse('todo-detail', kwargs={'pk': self.todo1.pk})
        data = {'title': 'Updated Todo', 'done': True}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.todo1.refresh_from_db()
        self.assertEqual(self.todo1.title, 'Updated Todo')
        self.assertTrue(self.todo1.done)

    def test_todo_detail_put_invalid_data(self):
        url = reverse('todo-detail', kwargs={'pk': self.todo1.pk})
        data = {'title': ''}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_todo_detail_delete(self):
        url = reverse('todo-detail', kwargs={'pk': self.todo1.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Todo.objects.count(), 1)

    def test_todo_toggle_put(self):
        url = reverse('todo-toggle', kwargs={'pk': self.todo1.pk})
        response = self.client.put(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.todo1.refresh_from_db()
        self.assertTrue(self.todo1.done) #It was False so has been toggled to True

    def test_todo_pending_get(self):
        url = reverse('todo-pending')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Todo 1')

    def test_create_todo_item_with_valid_title(self):
        url = reverse('todo-list')
        data = {'title': 'Buy groceries'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.count(), 3)  # Previous 2 + 1
        todo = Todo.objects.get(pk=response.data['id'])
        self.assertEqual(todo.title, 'Buy groceries')

    def test_create_todo_item_with_title_containing_special_characters(self):
        url = reverse('todo-list')
        data = {'title': 'Todo!@#$%^&*()_+'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.count(), 3) # Previous 2 + 1
        todo = Todo.objects.get(pk=response.data['id'])
        self.assertEqual(todo.title, 'Todo!@#$%^&*()_+')

    def test_reject_todo_item_creation_with_missing_title(self):
        url = reverse('todo-list')
        data = {}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)
        self.assertEqual(Todo.objects.count(), 2) #Original count

    def test_reject_todo_item_creation_with_empty_title(self):
        url = reverse('todo-list')
        data = {'title': ''}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)
        self.assertEqual(Todo.objects.count(), 2) #Original Count

    def test_add_todo_item_to_list_successful(self):
        url = reverse('todo-list')
        data = {'title': 'Buy groceries', 'done': False}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.count(), 3)
        todo = Todo.objects.get(pk=response.data['id'])

    def test_add_todo_item_idempotency_check(self):
        url = reverse('todo-list')
        data = {'title': 'Pay bills', 'done': False}
        response1 = self.client.post(url, data, format='json')
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        response2 = self.client.post(url, data, format='json')
        self.assertEqual(response2.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Todo.objects.filter(title='Pay bills').count(), 2)


    def test_add_todo_item_missing_required_fields(self):
        url = reverse('todo-list')
        data = {}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('title', response.data)
        self.assertEqual(Todo.objects.count(), 2)


    def test_remove_todo_item_by_valid_index(self):
        url = reverse('todo-detail', kwargs={'pk': self.todo1.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Todo.objects.count(), 1)

    def test_reject_removal_with_invalid_index_non_numeric(self):
        url = reverse('todo-detail', kwargs={'pk': 9999}) # Non existing PK
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_retrieve_all_todo_items_successfully(self):
        url = reverse('todo-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        self.assertEqual(response.data[0]['title'], 'Todo 1')
        self.assertEqual(response.data[1]['title'], 'Todo 2')


    def test_retrieve_empty_todo_list_when_no_items_exist(self):
        Todo.objects.all().delete()
        url = reverse('todo-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_list_all_pending_todo_items(self):
        url = reverse('todo-pending')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Todo 1')
        self.assertFalse(response.data[0]['done'])

    def test_list_pending_todo_items_empty_list(self):
        Todo.objects.all().update(done=True)
        url = reverse('todo-pending')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

    def test_toggle_todo_completion_status_success(self):
        url = reverse('todo-toggle', kwargs={'pk': self.todo1.pk})
        response = self.client.put(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.todo1.refresh_from_db()
        self.assertTrue(self.todo1.done)

    def test_toggle_todo_completion_status_from_complete_to_incomplete(self):
        url = reverse('todo-toggle', kwargs={'pk': self.todo2.pk})
        response = self.client.put(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.todo2.refresh_from_db()
        self.assertFalse(self.todo2.done)

    def test_toggle_todo_completion_status_invalid_todo_item_id(self):
        url = reverse('todo-toggle', kwargs={'pk': 999})
        response = self.client.put(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)