from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.http import HttpResponseForbidden
from dashboard.rbac import role_required, login_required_custom, get_user_role


@login_required_custom
@role_required('Admin')
def user_list(request):
    users = User.objects.prefetch_related('groups').order_by('username')
    groups = Group.objects.all()
    return render(request, 'users/user_list.html', {'users': users, 'groups': groups})


@login_required_custom
@role_required('Admin')
def user_create(request):
    groups = Group.objects.all()
    if request.method == 'POST':
        username  = request.POST.get('username', '').strip()
        password  = request.POST.get('password', '').strip()
        email     = request.POST.get('email', '').strip()
        group_id  = request.POST.get('group')
        is_active = request.POST.get('is_active') == 'on'

        if not username or not password:
            messages.error(request, 'Username and password are required.')
        elif User.objects.filter(username=username).exists():
            messages.error(request, f'Username "{username}" already exists.')
        else:
            user = User.objects.create_user(username=username, password=password, email=email)
            user.is_active = is_active
            user.save()
            if group_id:
                grp = Group.objects.get(pk=group_id)
                user.groups.add(grp)
            messages.success(request, f'User "{username}" created successfully.')
            return redirect('user_list')

    return render(request, 'users/user_form.html', {'groups': groups, 'action': 'Create'})


@login_required_custom
@role_required('Admin')
def user_edit(request, user_id):
    target = get_object_or_404(User, pk=user_id)
    groups = Group.objects.all()

    if request.method == 'POST':
        email      = request.POST.get('email', '').strip()
        group_id   = request.POST.get('group')
        is_active  = request.POST.get('is_active') == 'on'
        new_pass   = request.POST.get('password', '').strip()

        target.email     = email
        target.is_active = is_active
        if new_pass:
            target.set_password(new_pass)
        target.save()

        target.groups.clear()
        if group_id:
            grp = Group.objects.get(pk=group_id)
            target.groups.add(grp)

        messages.success(request, f'User "{target.username}" updated.')
        return redirect('user_list')

    current_group = target.groups.first()
    return render(request, 'users/user_form.html', {
        'groups': groups,
        'target': target,
        'current_group': current_group,
        'action': 'Edit',
    })


@login_required_custom
@role_required('Admin')
def user_toggle_active(request, user_id):
    target = get_object_or_404(User, pk=user_id)
    if target == request.user:
        messages.error(request, 'You cannot deactivate yourself.')
    else:
        target.is_active = not target.is_active
        target.save()
        state = 'activated' if target.is_active else 'deactivated'
        messages.success(request, f'User "{target.username}" {state}.')
    return redirect('user_list')
