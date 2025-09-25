"""
Serializers for todo_app.
"""
from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Category, Task


class UserSerializer(serializers.ModelSerializer):
    """Сериализатор для пользователя."""
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class CategorySerializer(serializers.ModelSerializer):
    """Сериализатор для категории."""
    
    task_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Category
        fields = ['id', 'name', 'description', 'color', 'task_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_task_count(self, obj):
        return obj.tasks.count()


class TaskSerializer(serializers.ModelSerializer):
    """Сериализатор для задачи."""
    
    user = UserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    category_id = serializers.CharField(write_only=True, required=False, allow_null=True)
    is_overdue = serializers.ReadOnlyField()
    tag_list = serializers.ReadOnlyField()
    
    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'status', 'priority',
            'user', 'category', 'category_id', 'created_at', 'updated_at',
            'due_date', 'completed_at', 'is_important', 'tags',
            'is_overdue', 'tag_list'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at', 'completed_at']
    
    def create(self, validated_data):
        # Удаляем category_id из validated_data, так как это write-only поле
        category_id = validated_data.pop('category_id', None)
        
        # Устанавливаем пользователя из контекста
        validated_data['user'] = self.context['request'].user
        
        # Устанавливаем категорию если указана
        if category_id:
            try:
                validated_data['category'] = Category.objects.get(id=category_id)
            except Category.DoesNotExist:
                pass
        
        return super().create(validated_data)
    
    def update(self, instance, validated_data):
        # Обрабатываем category_id
        category_id = validated_data.pop('category_id', None)
        
        if category_id is not None:
            if category_id:
                try:
                    instance.category = Category.objects.get(id=category_id)
                except Category.DoesNotExist:
                    instance.category = None
            else:
                instance.category = None
        
        return super().update(instance, validated_data)


class TaskCreateSerializer(serializers.ModelSerializer):
    """Упрощенный сериализатор для создания задачи."""
    
    category_id = serializers.CharField(required=False, allow_null=True)
    
    class Meta:
        model = Task
        fields = [
            'title', 'description', 'priority', 'category_id',
            'due_date', 'is_important', 'tags'
        ]
    
    def create(self, validated_data):
        category_id = validated_data.pop('category_id', None)
        
        # Получаем пользователя из данных или из контекста
        if 'user' in validated_data:
            from django.contrib.auth.models import User
            user_id = validated_data.pop('user')
            validated_data['user'] = User.objects.get(id=user_id)
        else:
            validated_data['user'] = self.context['request'].user
        
        if category_id:
            try:
                validated_data['category'] = Category.objects.get(id=category_id)
            except Category.DoesNotExist:
                pass
        
        return super().create(validated_data)
