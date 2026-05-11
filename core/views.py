from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib import messages
from .models import CustomUser
from django.contrib.auth.forms import AuthenticationForm
from django.urls import reverse

def signup_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        role = request.POST.get('role', 'user')

        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return render(request, 'core/signup.html')

        user = CustomUser.objects.create_user(username=username, email=email, password=password)
        user.phone = phone
        user.role = role
        user.save()

        login(request, user)
        return redirect_role_dashboard(user)
    
    return render(request, 'core/signup.html')

def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect_role_dashboard(user)
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'core/login.html')

def logout_view(request):
    logout(request)
    return redirect('core:login')

def redirect_role_dashboard(user):
    if user.role == 'admin':
        return redirect('adminpanel:dashboard')
    elif user.role == 'volunteer':
        return redirect('volunteer:dashboard')
    else:
        return redirect('user:dashboard')

def home_view(request):
    if request.user.is_authenticated:
        return redirect_role_dashboard(request.user)
    return redirect('core:login')
