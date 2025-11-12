# from django.shortcuts import render
# from employees.models import DynamicField

# # Create your views here.
# from rest_framework import generics
# from rest_framework.permissions import IsAuthenticated
# from django.contrib.auth.models import User
# from .serializers import RegisterSerializer, UserSerializer

# class RegisterView(generics.CreateAPIView):
#     queryset = User.objects.all()
#     serializer_class = RegisterSerializer

# class ProfileView(generics.RetrieveAPIView):
#     permission_classes = [IsAuthenticated]
#     serializer_class = UserSerializer

#     def get_object(self):
#         return self.request.user
    
# from rest_framework import generics, status
# from rest_framework.response import Response
# from rest_framework.permissions import IsAuthenticated
# from django.contrib.auth.models import User
# from django.contrib.auth.hashers import check_password

# class ChangePasswordView(generics.UpdateAPIView):
#     permission_classes = [IsAuthenticated]

#     def put(self, request, *args, **kwargs):
#         user = request.user
#         old_password = request.data.get("old_password")
#         new_password = request.data.get("new_password")

#         if not check_password(old_password, user.password):
#             return Response({"detail": "Old password is incorrect."}, status=status.HTTP_400_BAD_REQUEST)

#         user.set_password(new_password)
#         user.save()
#         return Response({"detail": "Password changed successfully."}, status=status.HTTP_200_OK)

    
    
    
# def index(request):
#     return render(request,'index.html')

# def form_builder(request):
#     fields = DynamicField.objects.all().order_by('order')
#     return render(request, 'form_builder.html', {'fields': fields})
