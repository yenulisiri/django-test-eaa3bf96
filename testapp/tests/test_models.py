from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Todo

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
    
    def test_model_creation(self):
        todo = Todo.objects.create(title='Test Todo')
        self.assertEqual(todo.title, 'Test Todo')
        self.assertFalse(todo.done)  # Default value should be False

    def test_model_methods(self):
        todo = Todo.objects.create(title='Test Todo', done=False)

        todo.mark_done()
        self.assertTrue(todo.done)
        todo.refresh_from_db()  # Reload from the database
        self.assertTrue(todo.done)

        todo.toggle()
        self.assertFalse(todo.done)
        todo.refresh_from_db()
        self.assertFalse(todo.done)

        todo.done = True
        self.assertTrue(todo.is_done())

    def test_model_str_method(self):
        todo = Todo.objects.create(title='My Task')
        self.assertEqual(str(todo), 'My Task')