from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.models import User
from django.db.models import Q
from .models import DynamicForm, Employee
from .serializers import (
    UserSerializer, ChangePasswordSerializer,
    DynamicFormSerializer, EmployeeSerializer
)
import json



def web_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, 'Login successful!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password')
    
    return render(request, 'login.html')

def web_register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        
        if password != password2:
            messages.error(request, 'Passwords do not match')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Email already exists')
        else:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('dashboard')
    
    return render(request, 'register.html')

@login_required
def web_logout(request):
    logout(request)
    messages.success(request, 'Logged out successfully')
    return redirect('web_login')

@login_required
def dashboard(request):
    return render(request, 'dashboard.html')

@login_required
def profile_view(request):
    return render(request, 'profile.html', {'user': request.user})

@login_required
def change_password_view(request):
    if request.method == 'POST':
        old_password = request.POST.get('old_password')
        new_password = request.POST.get('new_password')
        
        if request.user.check_password(old_password):
            request.user.set_password(new_password)
            request.user.save()
            messages.success(request, 'Password changed successfully')
            return redirect('profile')
        else:
            messages.error(request, 'Old password is incorrect')
    
    return render(request, 'change_password.html')

@login_required
def update_profile(request):
    if request.method == 'POST':
        request.user.first_name = request.POST.get('first_name')
        request.user.last_name = request.POST.get('last_name')
        request.user.email = request.POST.get('email')
        request.user.save()
        messages.success(request, 'Profile updated successfully')
        return redirect('profile')
    
    return render(request, 'profile.html', {'user': request.user})


@login_required
def form_builder(request):
    forms = DynamicForm.objects.filter(created_by=request.user)
    return render(request, 'form_builder.html', {'forms': forms})

@login_required
def create_form_ajax(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            form = DynamicForm.objects.create(
                name=data.get('name'),
                fields=data.get('fields', []),
                created_by=request.user
            )
            return JsonResponse({
                'success': True,
                'message': 'Form created successfully',
                'form': {
                    'id': form.id,
                    'name': form.name,
                    'fields': form.fields
                }
            })
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)
    
    return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)

@login_required
def update_form_ajax(request, form_id):
    if request.method == 'POST':
        try:
            form = get_object_or_404(DynamicForm, id=form_id, created_by=request.user)
            data = json.loads(request.body)
            form.name = data.get('name', form.name)
            form.fields = data.get('fields', form.fields)
            form.save()
            return JsonResponse({
                'success': True,
                'message': 'Form updated successfully',
                'form': {
                    'id': form.id,
                    'name': form.name,
                    'fields': form.fields
                }
            })
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)
    
    return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)

@login_required
def delete_form_ajax(request, form_id):
    if request.method == 'DELETE':
        try:
            form = get_object_or_404(DynamicForm, id=form_id, created_by=request.user)
            form.delete()
            return JsonResponse({'success': True, 'message': 'Form deleted successfully'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)
    
    return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)

@login_required
def get_form_ajax(request, form_id):
    try:
        form = get_object_or_404(DynamicForm, id=form_id, created_by=request.user)
        return JsonResponse({
            'success': True,
            'form': {
                'id': form.id,
                'name': form.name,
                'fields': form.fields
            }
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=400)



@login_required
def employee_list(request):
    forms = DynamicForm.objects.filter(created_by=request.user)
    employees = Employee.objects.filter(created_by=request.user)
    
    # Search functionality
    search = request.GET.get('search', '')
    if search:
        employees = employees.filter(
            Q(data__icontains=search) |
            Q(form__name__icontains=search)
        )
    
    return render(request, 'employee_list.html', {
        'forms': forms,
        'employees': employees,
        'search': search
    })

from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
import json

@login_required
def employee_create(request):
    forms_qs = DynamicForm.objects.filter(created_by=request.user)

   
    processed_forms = []
    for form in forms_qs:
        form_dict = {
            'id': form.id,
            'name': form.name,
            'fields': []
        }

        for field in form.fields:  
            f = field.copy()
            
            if f.get('type') == 'select' and f.get('options'):
                raw = f['options']
                f['option_list'] = [opt.strip() for opt in raw.split(',') if opt.strip()]
            else:
                f['option_list'] = []
            form_dict['fields'].append(f)

        processed_forms.append(form_dict)

    
    return render(request, 'employee_create.html', {
        'forms': processed_forms  
    })


@login_required
def create_employee_ajax(request):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)

    try:
        payload = json.loads(request.body)
        form_id = payload.get('form_id')
        employee_data = payload.get('data', {})

        form = get_object_or_404(DynamicForm, id=form_id, created_by=request.user)
        employee = Employee.objects.create(
            form=form,
            data=employee_data,
            created_by=request.user
        )

        return JsonResponse({
            'success': True,
            'message': 'Employee created successfully',
            'employee': {
                'id': employee.id,
                'form_name': form.name,
                'data': employee.data
            }
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=400)

@login_required
def employee_detail(request, employee_id):
    employee = get_object_or_404(Employee, id=employee_id, created_by=request.user)
    return render(request, 'employee_detail.html', {'employee': employee})

@login_required
def employee_edit(request, employee_id):
    employee = get_object_or_404(Employee, id=employee_id, created_by=request.user)

    
    form_dict = {
        'id': employee.form.id,
        'name': employee.form.name,
        'fields': []
    }

    for field in employee.form.fields:  
        f = field.copy()
        
        if f.get('type') == 'select' and f.get('options'):
            raw = f['options']
            f['option_list'] = [opt.strip() for opt in raw.split(',') if opt.strip()]
        else:
            f['option_list'] = []
        form_dict['fields'].append(f)

    return render(request, 'employee_edit.html', {
        'employee': employee,
        'form_data': form_dict  
    })

@login_required
def update_employee_ajax(request, employee_id):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)

    try:
        employee = get_object_or_404(Employee, id=employee_id, created_by=request.user)
        payload = json.loads(request.body)
        employee.data = payload.get('data', employee.data)
        employee.save()

        return JsonResponse({
            'success': True,
            'message': 'Employee updated successfully',
            'employee': {
                'id': employee.id,
                'form_name': employee.form.name,
                'data': employee.data
            }
        })
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=400)

@login_required
def delete_employee_ajax(request, employee_id):
    if request.method == 'DELETE':
        try:
            employee = get_object_or_404(Employee, id=employee_id, created_by=request.user)
            employee.delete()
            return JsonResponse({'success': True, 'message': 'Employee deleted successfully'})
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)}, status=400)
    
    return JsonResponse({'success': False, 'message': 'Invalid request'}, status=400)



@api_view(['POST'])
@permission_classes([AllowAny])
def api_register(request):
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': serializer.data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([AllowAny])
def api_login(request):
    username = request.data.get('username')
    password = request.data.get('password')
    user = authenticate(username=username, password=password)
    
    if user:
        refresh = RefreshToken.for_user(user)
        serializer = UserSerializer(user)
        return Response({
            'user': serializer.data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        })
    return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def api_change_password(request):
    serializer = ChangePasswordSerializer(data=request.data)
    if serializer.is_valid():
        user = request.user
        if user.check_password(serializer.data.get('old_password')):
            user.set_password(serializer.data.get('new_password'))
            user.save()
            return Response({'message': 'Password changed successfully'})
        return Response({'error': 'Wrong old password'}, status=status.HTTP_400_BAD_REQUEST)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT'])
@permission_classes([IsAuthenticated])
def api_profile(request):
    user = request.user
    if request.method == 'GET':
        serializer = UserSerializer(user)
        return Response(serializer.data)
    elif request.method == 'PUT':
        serializer = UserSerializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def api_form_list_create(request):
    if request.method == 'GET':
        forms = DynamicForm.objects.filter(created_by=request.user)
        serializer = DynamicFormSerializer(forms, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        serializer = DynamicFormSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def api_form_detail(request, pk):
    try:
        form = DynamicForm.objects.get(pk=pk, created_by=request.user)
    except DynamicForm.DoesNotExist:
        return Response({'error': 'Form not found'}, status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'GET':
        serializer = DynamicFormSerializer(form)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = DynamicFormSerializer(form, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        form.delete()
        return Response({'message': 'Form deleted successfully'}, status=status.HTTP_204_NO_CONTENT)

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def api_employee_list_create(request):
    if request.method == 'GET':
        employees = Employee.objects.filter(created_by=request.user)
        search = request.GET.get('search', '')
        if search:
            employees = employees.filter(
                Q(data__icontains=search) |
                Q(form__name__icontains=search)
            )
        serializer = EmployeeSerializer(employees, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        serializer = EmployeeSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def api_employee_detail(request, pk):
    try:
        employee = Employee.objects.get(pk=pk, created_by=request.user)
    except Employee.DoesNotExist:
        return Response({'error': 'Employee not found'}, status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'GET':
        serializer = EmployeeSerializer(employee)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = EmployeeSerializer(employee, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        employee.delete()
        return Response({'message': 'Employee deleted successfully'}, status=status.HTTP_204_NO_CONTENT)