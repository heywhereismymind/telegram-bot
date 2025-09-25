"""
Models for todo_app.
"""
import hashlib
import time
from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class CustomPKMixin:
    """Mixin для создания кастомных первичных ключей."""
    
    @classmethod
    def generate_pk(cls):
        """Генерирует уникальный строковый PK на основе времени и хеша."""
        timestamp = str(int(time.time() * 1000000))  # микросекунды
        content = f"{cls.__name__}_{timestamp}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]


class Category(CustomPKMixin, models.Model):
    """Модель категории задач."""
    
    id = models.CharField(max_length=16, primary_key=True, editable=False)
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    color = models.CharField(max_length=7, default='#007bff', help_text='Hex color code')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ['name']
    
    def save(self, *args, **kwargs):
        if not self.id:
            self.id = self.generate_pk()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name


class Task(CustomPKMixin, models.Model):
    """Модель задачи."""
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]
    
    id = models.CharField(max_length=16, primary_key=True, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    
    # Связи
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tasks')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='tasks')
    
    # Даты
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    due_date = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Дополнительные поля
    is_important = models.BooleanField(default=False)
    tags = models.CharField(max_length=500, blank=True, help_text='Comma-separated tags')
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['due_date']),
            models.Index(fields=['created_at']),
        ]
    
    def save(self, *args, **kwargs):
        if not self.id:
            self.id = self.generate_pk()
        
        # Автоматически устанавливаем completed_at при изменении статуса
        if self.status == 'completed' and not self.completed_at:
            self.completed_at = timezone.now()
        elif self.status != 'completed' and self.completed_at:
            self.completed_at = None
            
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"
    
    @property
    def is_overdue(self):
        """Проверяет, просрочена ли задача."""
        if not self.due_date or self.status == 'completed':
            return False
        return timezone.now() > self.due_date
    
    @property
    def tag_list(self):
        """Возвращает список тегов."""
        if not self.tags:
            return []
        return [tag.strip() for tag in self.tags.split(',') if tag.strip()]
    
    def set_tags(self, tags_list):
        """Устанавливает теги из списка."""
        self.tags = ', '.join(tags_list)
