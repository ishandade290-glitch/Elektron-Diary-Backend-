from django.contrib.auth.models import AbstractUser
from django.db import models
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
import uuid
import random


class User(AbstractUser):
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    email = models.EmailField(unique=True)  
    points = models.IntegerField(default=0)
    level = models.IntegerField(default=1)

    def __str__(self):
        return self.username


class EmailVerificationCode(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    code = models.CharField(max_length=6, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(blank=True, null=True)
    is_verified = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = str(random.randint(100000, 999999))
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(minutes=10)
        super().save(*args, **kwargs)

    def is_expired(self):
        return timezone.now() > self.expires_at


class Subject(models.Model):
    title = models.CharField(max_length=150)

    def __str__(self):
        return self.title


class Lesson(models.Model):
    users = models.ManyToManyField(User, blank=True, related_name="lessons")
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="lessons")
    date = models.DateField(blank=True, null=True)
    start_time = models.TimeField()
    end_time = models.TimeField()

    def __str__(self):
        return f"{self.subject.title} | {self.date}"


class Homework(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="homeworks")
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    deadline = models.DateTimeField()
    difficulty = models.IntegerField(default=1)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} - {self.lesson.subject.title}"

    def save(self, *args, **kwargs):
        creating_history = False
        if self.pk:
            old = Homework.objects.get(pk=self.pk)
            if not old.is_completed and self.is_completed:
                creating_history = True
        else:
            if self.is_completed:
                creating_history = True

        super().save(*args, **kwargs)

        if creating_history:
            for user in self.lesson.users.all():
                HomeworkHistory.objects.create(user=user,homework=self,score=self.difficulty * 10,difficulty=self.difficulty)


class HomeworkHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="homework_history")
    homework = models.ForeignKey(Homework, on_delete=models.CASCADE, related_name="history")
    completed_at = models.DateTimeField(auto_now_add=True)
    score = models.IntegerField(default=0)  # очки за задание
    difficulty = models.IntegerField(blank=True, null=True)
    feedback = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} completed {self.homework.title} at {self.completed_at}"

class Remind(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="reminders")
    homework = models.ForeignKey(Homework, on_delete=models.CASCADE, related_name="reminders")
    remind_at = models.DateTimeField()
    is_sent = models.BooleanField(default=False)

    def __str__(self):
        return f"Remind for {self.user.username} at {self.remind_at}"
    