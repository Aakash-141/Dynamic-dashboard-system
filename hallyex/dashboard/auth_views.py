from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User, Group
from django.contrib import messages
from dashboard.rbac import login_required_custom, role_required


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            if not user.is_active:
                messages.error(request, 'Your account is inactive. Contact an administrator.')
            else:
                login(request, user)
                return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'auth/login.html')


def logout_view(request):
    logout(request)
    return redirect('dashboard')


@login_required_custom
@role_required('Admin')
def register_view(request):
    groups = Group.objects.all()

    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name  = request.POST.get('last_name', '').strip()
        email      = request.POST.get('email', '').strip()
        username   = request.POST.get('username', '').strip()
        password   = request.POST.get('password', '').strip()
        confirm    = request.POST.get('confirm_password', '').strip()
        group_id   = request.POST.get('role', '')

        errors = []

        if not all([first_name, last_name, email, username, password, confirm, group_id]):
            errors.append('All fields are required.')
        if password != confirm:
            errors.append('Passwords do not match.')
        if len(password) < 8:
            errors.append('Password must be at least 8 characters.')
        if User.objects.filter(username=username).exists():
            errors.append(f'Username "{username}" is already taken.')
        if User.objects.filter(email=email).exists():
            errors.append(f'An account with email "{email}" already exists.')

        if errors:
            for e in errors:
                messages.error(request, e)
        else:
            user = User.objects.create_user(
                username=username,
                password=password,
                email=email,
                first_name=first_name,
                last_name=last_name,
            )
            try:
                grp = Group.objects.get(pk=group_id)
                user.groups.add(grp)
            except Group.DoesNotExist:
                pass

            messages.success(request, f'Account for {first_name} has been created.')
            return redirect('user_list')

    return render(request, 'auth/register.html', {'groups': groups})

