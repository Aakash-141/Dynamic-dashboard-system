from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from dashboard.rbac import login_required_custom, role_required
from .forms import WidgetForm
from .models import Widget


@login_required_custom
@role_required('Admin', 'Dashboard Manager')
def create_widget(request):
    if request.method == 'POST':
        form = WidgetForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Widget created successfully.')
            return redirect('dashboard')
    else:
        form = WidgetForm()
    return render(request, 'widgets/create_widget.html', {'form': form, 'action': 'Create'})


@login_required_custom
@role_required('Admin', 'Dashboard Manager')
def edit_widget(request, widget_id):
    widget = get_object_or_404(Widget, pk=widget_id)
    if request.method == 'POST':
        form = WidgetForm(request.POST, instance=widget)
        if form.is_valid():
            form.save()
            messages.success(request, 'Widget updated.')
            return redirect('dashboard')
    else:
        form = WidgetForm(instance=widget)
    return render(request, 'widgets/create_widget.html', {'form': form, 'widget': widget, 'action': 'Edit'})


@login_required_custom
@role_required('Admin', 'Dashboard Manager')
def delete_widget(request, widget_id):
    widget = get_object_or_404(Widget, pk=widget_id)
    widget.delete()
    messages.success(request, 'Widget deleted.')
    return redirect('dashboard')
