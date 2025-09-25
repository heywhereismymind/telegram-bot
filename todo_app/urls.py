"""
URL configuration for todo_app.
"""
from django.urls import path
from . import views

urlpatterns = [
    # Categories
    path('categories/', views.CategoryListCreateView.as_view(), name='category-list-create'),
    path('categories/<str:pk>/', views.CategoryDetailView.as_view(), name='category-detail'),
    
    # Tasks
    path('tasks/', views.TaskListCreateView.as_view(), name='task-list-create'),
    path('tasks/<str:pk>/', views.TaskDetailView.as_view(), name='task-detail'),
    
    # User-specific endpoints
    path('users/<int:user_id>/tasks/', views.user_tasks, name='user-tasks'),
    path('users/<int:user_id>/statistics/', views.task_statistics, name='task-statistics'),
    path('users/create/', views.create_user, name='create-user'),
]
