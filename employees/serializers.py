from rest_framework import serializers
from django.contrib.auth.models import User
from .models import DynamicForm, Employee

class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'first_name', 'last_name')
    
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user

class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True)

class DynamicFormSerializer(serializers.ModelSerializer):
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = DynamicForm
        fields = ('id', 'name', 'fields', 'created_by', 'created_by_username', 'created_at', 'updated_at')
        read_only_fields = ('created_by', 'created_at', 'updated_at')

class EmployeeSerializer(serializers.ModelSerializer):
    form_name = serializers.CharField(source='form.name', read_only=True)
    form_fields = serializers.JSONField(source='form.fields', read_only=True)
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    
    class Meta:
        model = Employee
        fields = ('id', 'form', 'form_name', 'form_fields', 'data', 'created_by', 'created_by_username', 'created_at', 'updated_at')
        read_only_fields = ('created_by', 'created_at', 'updated_at')