from django.db import models

class Customer(models.Model):
    COUNTRY_CHOICES = [
        ('United States', 'United States'),
        ('Canada', 'Canada'),
        ('Australia', 'Australia'),
        ('Singapore', 'Singapore'),
        ('Hong Kong', 'Hong Kong'),
    ]

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20)
    street_address = models.CharField(max_length=255)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100, choices=COUNTRY_CHOICES)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class Order(models.Model):
    PRODUCT_CHOICES = [
        ('Fiber Internet 300 Mbps', 'Fiber Internet 300 Mbps'),
        ('5GUnlimited Mobile Plan', '5GUnlimited Mobile Plan'),
        ('Fiber Internet 1 Gbps', 'Fiber Internet 1 Gbps'),
        ('Business Internet 500 Mbps', 'Business Internet 500 Mbps'),
        ('VoIP Corporate Package', 'VoIP Corporate Package'),
    ]

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('In progress', 'In progress'),
        ('Completed', 'Completed'),
    ]

    CREATED_BY_CHOICES = [
        ('Mr. Michael Harris', 'Mr. Michael Harris'),
        ('Mr. Ryan Cooper', 'Mr. Ryan Cooper'),
        ('Ms. Olivia Carter', 'Ms. Olivia Carter'),
        ('Mr. Lucas Martin', 'Mr. Lucas Martin'),
    ]

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='orders')
    product = models.CharField(max_length=100, choices=PRODUCT_CHOICES)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Pending')
    created_by = models.CharField(max_length=100, choices=CREATED_BY_CHOICES)
    order_date = models.DateTimeField(auto_now_add=True)

    from django.contrib.auth.models import User
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_orders')
    
    def save(self, *args, **kwargs):
        if self.quantity and self.unit_price:
            self.total_amount = self.quantity * self.unit_price
        super().save(*args, **kwargs)

    class Meta:
        permissions = [
            ("create_order", "Can create order"),
            ("edit_order", "Can edit order"),
        ]

    def __str__(self):
        return f"Order {self.id} - {self.product} for {self.customer}"
