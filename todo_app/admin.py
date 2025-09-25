"""
Admin configuration for todo_app.
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import Category, Task


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'color_display', 'task_count', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    readonly_fields = ['id', 'created_at', 'updated_at']
    
    def color_display(self, obj):
        return format_html(
            '<span style="color: {};">●</span> {}',
            obj.color,
            obj.color
        )
    color_display.short_description = 'Color'
    
    def task_count(self, obj):
        return obj.tasks.count()
    task_count.short_description = 'Tasks Count'


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'category', 'status', 'priority', 'due_date', 'created_at', 'is_overdue_display']
    list_filter = ['status', 'priority', 'category', 'is_important', 'created_at', 'due_date']
    search_fields = ['title', 'description', 'tags', 'user__username']
    readonly_fields = ['id', 'created_at', 'updated_at', 'completed_at']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'description', 'user', 'category')
        }),
        ('Status & Priority', {
            'fields': ('status', 'priority', 'is_important')
        }),
        ('Dates', {
            'fields': ('due_date', 'created_at', 'updated_at', 'completed_at')
        }),
        ('Additional', {
            'fields': ('tags',),
            'classes': ('collapse',)
        }),
        ('System', {
            'fields': ('id',),
            'classes': ('collapse',)
        }),
    )
    
    def is_overdue_display(self, obj):
        if obj.is_overdue:
            return format_html('<span style="color: red;">⚠️ Overdue</span>')
        return ''
    is_overdue_display.short_description = 'Overdue'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('user', 'category')
