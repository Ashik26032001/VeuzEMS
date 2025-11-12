from django.contrib import admin
from .models import DynamicForm, Employee

@admin.register(DynamicForm)
class DynamicFormAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'created_by', 'created_at')
    search_fields = ('name',)
    list_filter = ('created_at',)

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('id', 'form', 'created_by', 'created_at')
    list_filter = ('form', 'created_at')
    search_fields = ('data',)