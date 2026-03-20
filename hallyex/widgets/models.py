from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
import re

def validate_hex_color(value):
    if value and not re.match(r'^#(?:[0-9a-fA-F]{3}){1,2}$', value):
        from django.core.exceptions import ValidationError
        raise ValidationError('Must be a valid HEX color code.')

class Widget(models.Model):
    WIDGET_TYPES = [
        ('KPI', 'KPI'),
        ('BAR_CHART', 'Bar Chart'),
        ('LINE_CHART', 'Line Chart'),
        ('AREA_CHART', 'Area Chart'),
        ('SCATTER_CHART', 'Scatter Chart'),
        ('PIE_CHART', 'Pie Chart'),
        ('TABLE', 'Table'),
    ]

    title = models.CharField(max_length=255)
    widget_type = models.CharField(max_length=50, choices=WIDGET_TYPES)
    description = models.TextField(blank=True, null=True)
    width = models.PositiveIntegerField(default=1)  # CSS Grid span
    height = models.PositiveIntegerField(default=1) # CSS Grid span

    # KPI Widget Fields
    metric = models.CharField(max_length=100, blank=True, null=True)
    aggregation = models.CharField(
        max_length=50,
        choices=[('Sum', 'Sum'), ('Average', 'Average'), ('Count', 'Count')],
        blank=True, null=True
    )
    data_format = models.CharField(max_length=50, blank=True, null=True)
    decimal_precision = models.PositiveIntegerField(validators=[MinValueValidator(0)], blank=True, null=True)

    # Chart Widgets Fields (Bar, Line, Area, Scatter)
    x_axis = models.CharField(max_length=100, blank=True, null=True)
    y_axis = models.CharField(max_length=100, blank=True, null=True)
    chart_color = models.CharField(max_length=7, blank=True, null=True, validators=[validate_hex_color], help_text="Example: #54bd95")
    show_data_label = models.BooleanField(default=False)

    # Pie Chart Widget Fields
    chart_data = models.CharField(max_length=100, blank=True, null=True)
    show_legend = models.BooleanField(default=True)

    # Table Widget Fields
    columns = models.TextField(blank=True, null=True, help_text="Comma-separated list of columns")
    sort_by = models.CharField(max_length=50, blank=True, null=True)
    pagination = models.IntegerField(choices=[(5, '5'), (10, '10'), (15, '15')], default=10, blank=True, null=True)
    apply_filter = models.TextField(blank=True, null=True, help_text="JSON or specific format for filters")
    font_size = models.IntegerField(validators=[MinValueValidator(12), MaxValueValidator(18)], blank=True, null=True)
    header_background = models.CharField(max_length=7, blank=True, null=True, validators=[validate_hex_color])

    class Meta:
        permissions = [
            ("create_widget", "Can create widget"),
            ("edit_widget", "Can edit widget"),
            ("view_dashboard", "Can view dashboard"),
            ("manage_users", "Can manage users"),
        ]

    def __str__(self):
        return f"{self.title} ({self.widget_type})"
