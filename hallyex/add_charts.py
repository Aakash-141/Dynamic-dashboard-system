import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'halleyx_dashboard.settings')
django.setup()

from widgets.models import Widget

new_widgets = [
    {
        'title': 'Revenue Distribution by Product',
        'widget_type': 'BAR_CHART',
        'description': 'Total capital gained separated by subscription tiers.',
        'width': 6,
        'height': 2,
        'x_axis': 'Product',
        'y_axis': 'Total amount',
        'chart_color': '#34d399',
    },
    {
        'title': 'Sales Volume by Representative',
        'widget_type': 'LINE_CHART',
        'description': 'Tracking quantities distributed per active employee.',
        'width': 6,
        'height': 2,
        'x_axis': 'Created by',
        'y_axis': 'Quantity',
        'chart_color': '#60a5fa',
    },
    {
        'title': 'Product Order Ratios',
        'widget_type': 'PIE_CHART',
        'description': 'Overall percentage of order origins by product choice.',
        'width': 4,
        'height': 2,
        'chart_data': 'Product',
    },
    {
        'title': 'Fulfillment Pipeline Value',
        'widget_type': 'AREA_CHART',
        'description': 'Capital mapped over fulfillment status states.',
        'width': 8,
        'height': 2,
        'x_axis': 'Status',
        'y_axis': 'Total amount',
        'chart_color': '#a78bfa',
    }
]

print("Adding charts dynamically...")
for w_data in new_widgets:
    w = Widget.objects.create(**w_data)
    print(f"- Created {w.title} ({w.widget_type})")
print(f"Successfully created {len(new_widgets)} new chart widgets!")
