from django.shortcuts import render, redirect
from django.contrib import messages
from dashboard.rbac import login_required_custom, role_required
from .forms import CustomerForm, OrderForm
from .models import Customer, Order


@login_required_custom
@role_required('Admin', 'Sales Executive')
def create_order(request):
    if request.method == 'POST':
        customer_form = CustomerForm(request.POST)
        order_form    = OrderForm(request.POST)

        email    = request.POST.get('email')
        existing = Customer.objects.filter(email=email).first()

        if existing:
            if order_form.is_valid():
                order          = order_form.save(commit=False)
                order.customer = existing
                order.user     = request.user
                order.save()
                messages.success(request, 'Order added for existing customer.')
                return redirect('create_order')
        else:
            if customer_form.is_valid() and order_form.is_valid():
                customer       = customer_form.save()
                order          = order_form.save(commit=False)
                order.customer = customer
                order.user     = request.user
                order.save()
                messages.success(request, 'Customer & Order created.')
                return redirect('create_order')
            else:
                if not customer_form.is_valid():
                    messages.error(request, 'Fix errors in Customer Information.')
    else:
        customer_form = CustomerForm()
        order_form    = OrderForm()

    return render(request, 'orders/create_order.html', {
        'customer_form': customer_form,
        'order_form':    order_form,
    })


@login_required_custom
@role_required('Admin', 'Dashboard Manager', 'Sales Executive', 'Viewer')
def order_list(request):
    user = request.user
    role_names = set(user.groups.values_list('name', flat=True))

    if user.is_superuser or ('Admin' in role_names) or ('Dashboard Manager' in role_names):
        orders = Order.objects.select_related('customer', 'user')
    else:
        # Sales & Viewer only see their own
        orders = Order.objects.filter(user=user).select_related('customer')

    # Filters
    status_filter = request.GET.get('status')
    product_filter = request.GET.get('product')
    time_filter = request.GET.get('time_range')
    
    if status_filter and status_filter != 'All':
        orders = orders.filter(status=status_filter)
        
    if product_filter and product_filter != 'All':
        orders = orders.filter(product=product_filter)
        
    if time_filter and time_filter != 'all':
        from datetime import timedelta
        from django.utils import timezone
        now = timezone.now()
        if time_filter == '7d': orders = orders.filter(order_date__gte=now - timedelta(days=7))
        elif time_filter == '30d': orders = orders.filter(order_date__gte=now - timedelta(days=30))
        elif time_filter == '90d': orders = orders.filter(order_date__gte=now - timedelta(days=90))
        elif time_filter == '1y': orders = orders.filter(order_date__gte=now - timedelta(days=365))

    orders = orders.order_by('-order_date')

    return render(request, 'orders/order_list.html', {
        'orders': orders,
        'status_filter': status_filter,
        'product_filter': product_filter,
        'time_filter': time_filter
    })


@login_required_custom
@role_required('Admin', 'Sales Executive')
def edit_order(request, order_id):
    from django.shortcuts import get_object_or_404
    user  = request.user
    order = get_object_or_404(Order, pk=order_id)

    # Sales can only edit their own orders
    role_names = set(user.groups.values_list('name', flat=True))
    if 'Sales Executive' in role_names and order.user != user:
        from django.http import HttpResponseForbidden
        return HttpResponseForbidden("You can only edit your own orders.")

    if request.method == 'POST':
        form = OrderForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, 'Order updated.')
            return redirect('order_list')
    else:
        form = OrderForm(instance=order)

    return render(request, 'orders/edit_order.html', {'form': form, 'order': order})


@login_required_custom
@role_required('Admin')
def delete_order(request, order_id):
    from django.shortcuts import get_object_or_404
    order = get_object_or_404(Order, pk=order_id)
    order.delete()
    messages.success(request, 'Order deleted.')
    return redirect('order_list')
