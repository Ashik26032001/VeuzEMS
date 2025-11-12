from django.db import models

# Create your models here.

from django.contrib.auth.models import User

class DynamicForm(models.Model):
    name = models.CharField(max_length=200)
    fields = models.JSONField(default=list)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['-created_at']

class Employee(models.Model):
    form = models.ForeignKey(DynamicForm, on_delete=models.CASCADE, related_name='employees')
    data = models.JSONField(default=dict)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Employee {self.id} - {self.form.name}"

    class Meta:
        ordering = ['-created_at']
    
    

