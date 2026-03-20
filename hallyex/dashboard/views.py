from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from widgets.models import Widget
from orders.models import Order
from django.db.models import Sum, Avg, Count
from django.core.serializers.json import DjangoJSONEncoder
from dashboard.rbac import login_required_custom, get_user_role
import json


def get_widget_data(widget, filters=None, is_guest=False):
    queryset = Order.objects.all()

    if filters:
        if filters.get('time_range') and filters['time_range'] != 'all':
            from datetime import timedelta
            from django.utils import timezone
            now = timezone.now()
            tr = filters['time_range']
            if tr == '7d': queryset = queryset.filter(order_date__gte=now - timedelta(days=7))
            elif tr == '30d': queryset = queryset.filter(order_date__gte=now - timedelta(days=30))
            elif tr == '90d': queryset = queryset.filter(order_date__gte=now - timedelta(days=90))
            elif tr == '1y': queryset = queryset.filter(order_date__gte=now - timedelta(days=365))
            
        if filters.get('status') and filters.get('status') != 'All':
            queryset = queryset.filter(status=filters['status'])
            
        if filters.get('sort'):
            if filters['sort'] == 'asc':
                queryset = queryset.order_by('id')
            elif filters['sort'] == 'desc':
                queryset = queryset.order_by('-id')

    if widget.widget_type == 'KPI':
        if not widget.metric or not widget.aggregation:
            return 0

        field_map = {
            'Customer ID':   'customer__id',
            'Customer name': 'customer__first_name',
            'Email id':      'customer__email',
            'Address':       'customer__street_address',
            'Order date':    'order_date',
            'Product':       'product',
            'Created by':    'created_by',
            'Status':        'status',
            'Total amount':  'total_amount',
            'Unit price':    'unit_price',
            'Quantity':      'quantity',
        }
        field = field_map.get(widget.metric, 'id')

        if widget.aggregation == 'Sum':
            result = queryset.aggregate(res=Sum(field))['res']
        elif widget.aggregation == 'Average':
            result = queryset.aggregate(res=Avg(field))['res']
        elif widget.aggregation == 'Count':
            result = queryset.aggregate(res=Count(field))['res']
        else:
            result = 0

        return result or 0

    elif widget.widget_type in ['BAR_CHART', 'LINE_CHART', 'AREA_CHART', 'SCATTER_CHART']:
        if not widget.x_axis or not widget.y_axis:
            return {'labels': [], 'data': []}

        field_map = {
            'Product':      'product',
            'Quantity':     'quantity',
            'Unit price':   'unit_price',
            'Total amount': 'total_amount',
            'Status':       'status',
            'Created by':   'created_by',
        }
        x_field = field_map.get(widget.x_axis, 'product')
        y_field = field_map.get(widget.y_axis, 'total_amount')
        data = queryset.values(x_field).annotate(y_val=Sum(y_field)).order_by(x_field)
        labels = [str(item[x_field]) for item in data]
        values = [float(item['y_val'] or 0) for item in data]
        return {'labels': labels, 'data': values}

    elif widget.widget_type == 'PIE_CHART':
        if not widget.chart_data:
            return {'labels': [], 'data': []}
        field_map = {
            'Product':      'product',
            'Quantity':     'quantity',
            'Unit price':   'unit_price',
            'Total amount': 'total_amount',
            'Status':       'status',
            'Created by':   'created_by',
        }
        group_field = field_map.get(widget.chart_data, 'product')
        data = queryset.values(group_field).annotate(count=Count('id')).order_by('-count')
        labels = [str(item[group_field]) for item in data]
        values = [item['count'] for item in data]
        return {'labels': labels, 'data': values}

    elif widget.widget_type == 'TABLE':
        if widget.apply_filter:
            for line in widget.apply_filter.split('\n'):
                if '=' in line:
                    key, val = line.split('=', 1)
                    key = key.strip(); val = val.strip()
                    field_map = {
                        'Customer ID':   'customer__id',
                        'Customer name': 'customer__first_name',
                        'Status':        'status',
                        'Product':       'product',
                        'Created by':    'created_by'
                    }
                    if key in field_map:
                        queryset = queryset.filter(**{field_map[key]: val})

        if widget.sort_by:
            sort_map = {
                'Order date': 'order_date',
                'Ascending':  'id',
                'Descending': '-id',
            }
            queryset = queryset.order_by(sort_map.get(widget.sort_by, '-id'))
        else:
            queryset = queryset.order_by('-id')

        columns = [c.strip() for c in (widget.columns or '').split(',')] if widget.columns else []
        paginated = queryset[:widget.pagination] if widget.pagination else queryset[:10]

        rows = []
        if columns:
            field_map = {
                'Customer ID':   'customer_id',
                'Customer name': 'customer__first_name',
                'Email id':      'customer__email',
                'Phone number':  'customer__phone_number',
                'Address':       'customer__street_address',
                'Order ID':      'id',
                'Order date':    'order_date',
                'Product':       'product',
                'Quantity':      'quantity',
                'Unit price':    'unit_price',
                'Total amount':  'total_amount',
                'Status':        'status',
                'Created by':    'created_by'
            }
            mapped = [field_map.get(c, 'id') for c in columns]
            for item in paginated.values(*mapped):
                row_vals = []
                for c, key in zip(columns, mapped):
                    val = item.get(key)
                    if is_guest and c in ('Customer ID', 'Customer name', 'Email id', 'Phone number', 'Address', 'Created by', 'Product'):
                        val = '[Hidden]'
                    elif c == 'Total amount' and val is not None:
                        val = f"₹{val}"
                    row_vals.append(val)
                rows.append({'is_dict': True, 'vals': row_vals})
        else:
            for item in paginated:
                rows.append({'is_dict': False, 'obj': {
                    'id': item.id,
                    'customer': {'first_name': '[Hidden]', 'last_name': ''} if is_guest else {'first_name': item.customer.first_name, 'last_name': item.customer.last_name},
                    'product': '[Hidden]' if is_guest else item.product,
                    'quantity': item.quantity,
                    'total_amount': float(item.total_amount) if item.total_amount else 0,
                    'status': item.status,
                    'created_by': '[Hidden]' if is_guest else item.created_by
                }})

        return {'rows': rows, 'columns': columns}

    return None


def dashboard_view(request):
    widgets = Widget.objects.all()
    dashboard_data = []
    is_guest = not request.user.is_authenticated
    role = 'Guest' if is_guest else get_user_role(request.user)
    can_manage = not is_guest and role in ('Admin', 'Dashboard Manager')

    for widget in widgets:
        if is_guest and widget.widget_type not in ['BAR_CHART', 'LINE_CHART', 'AREA_CHART', 'SCATTER_CHART', 'PIE_CHART']:
            continue
            
        data = get_widget_data(widget, is_guest=is_guest)
        json_data = None
        if widget.widget_type in ['BAR_CHART', 'LINE_CHART', 'AREA_CHART', 'SCATTER_CHART', 'PIE_CHART']:
            json_data = json.dumps(data, cls=DjangoJSONEncoder)

        dashboard_data.append({
            'widget':    widget,
            'data':      data,
            'json_data': json_data,
        })

    return render(request, 'dashboard/index.html', {
        'dashboard_data': dashboard_data,
        'can_manage':     can_manage,
        'user_role':      role,
    })

def widget_data_api(request, widget_id):
    widget = get_object_or_404(Widget, pk=widget_id)
    is_guest = not request.user.is_authenticated
    filters = {
        'time_range': request.GET.get('time_range'),
        'status': request.GET.get('status'),
        'sort': request.GET.get('sort'),
    }
    data = get_widget_data(widget, filters, is_guest=is_guest)
    return JsonResponse({'data': data})
