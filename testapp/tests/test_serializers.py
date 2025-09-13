from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Todo
from testapp.serializers import TodoSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.todo_data = {'title': 'Buy groceries', 'done': False}
        self.todo = Todo.objects.create(title='Existing Todo', done=True)

    def test_serializer_valid_data(self):
        serializer = TodoSerializer(data=self.todo_data)
        self.assertTrue(serializer.is_valid())
        validated_data = serializer.validated_data
        self.assertEqual(validated_data['title'], 'Buy groceries')
        self.assertFalse(validated_data['done'])

        todo = serializer.save()
        self.assertEqual(Todo.objects.count(), 2)  # Existing + New
        self.assertEqual(todo.title, 'Buy groceries')
        self.assertFalse(todo.done)


    def test_serializer_invalid_data(self):
        invalid_data = {'done': True}
        serializer = TodoSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)

        empty_title_data = {'title': '', 'done': False}
        serializer = TodoSerializer(data=empty_title_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)

    def test_serializer_update(self):
        new_data = {'title': 'Updated Title', 'done': False}
        serializer = TodoSerializer(self.todo, data=new_data)
        self.assertTrue(serializer.is_valid())
        serializer.save()

        self.todo.refresh_from_db()
        self.assertEqual(self.todo.title, 'Updated Title')
        self.assertFalse(self.todo.done)

    def test_serializer_read(self):
        serializer = TodoSerializer(self.todo)
        expected_data = {
            'id': self.todo.id,
            'title': 'Existing Todo',
            'done': True
        }
        self.assertEqual(serializer.data, expected_data)