from django.db import models
from django.contrib.auth.models import User

class Todo(models.Model):
    title = models.CharField(max_length=200)
    done = models.BooleanField(default=False)

    def mark_done(self):
        self.done = True
        self.save()

    def toggle(self):
        self.done = not self.done
        self.save()

    def is_done(self):
        return self.done

    def __str__(self):
        return self.title