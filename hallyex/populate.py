import os
import django
import random
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'halleyx_dashboard.settings')
django.setup()

from django.utils import timezone
from orders.models import Customer, Order
from django.contrib.auth.models import User

# List of existing users to randomly assign
users = list(User.objects.all())

PRODUCTS = [
    ('Fiber Internet 300 Mbps', 49.99),
    ('5GUnlimited Mobile Plan', 35.00),
    ('Fiber Internet 1 Gbps', 89.99),
    ('Business Internet 500 Mbps', 120.00),
    ('VoIP Corporate Package', 150.00),
]
STATUSES = ['Pending', 'In progress', 'Completed']
CREATED_BY = [
    'Mr. Michael Harris',
    'Mr. Ryan Cooper',
    'Ms. Olivia Carter',
    'Mr. Lucas Martin',
]
COUNTRIES = ['United States', 'Canada', 'Australia', 'Singapore', 'Hong Kong']
CITIES = ['New York', 'Toronto', 'Sydney', 'London', 'San Francisco', 'Chicago']

first_names = ['Emily', 'Jacob', 'Michael', 'Sarah', 'Jessica', 'David', 'Chris', 'Amanda', 'Matthew', 'Brian', 'Kevin', 'Lauren', 'Nicole', 'Justin', 'Rachel']
last_names = ['Smith', 'Johnson', 'Williams', 'Jones', 'Brown', 'Davis', 'Miller', 'Wilson', 'Moore', 'Taylor', 'Anderson', 'Thomas', 'Jackson', 'White', 'Harris']

print("Generating 25 customers...")
customers = []
for i in range(25):
    fn = random.choice(first_names)
    ln = random.choice(last_names)
    email = f"{fn.lower()}.{ln.lower()}{random.randint(1000, 9999)}@example.com"
    c, created = Customer.objects.get_or_create(
        email=email,
        defaults={
            'first_name': fn,
            'last_name': ln,
            'phone_number': f"+1 {random.randint(200,999)} {random.randint(100,999)} {random.randint(1000,9999)}",
            'street_address': f"{random.randint(10, 9999)} Random Street",
            'city': random.choice(CITIES),
            'state': "State",
            'postal_code': str(random.randint(10000, 99999)),
            'country': random.choice(COUNTRIES)
        }
    )
    customers.append(c)

print("Generating 80 orders...")
now = timezone.now()
for i in range(80):
    c = random.choice(customers)
    p_name, p_price = random.choice(PRODUCTS)
    qty = random.randint(1, 10)
    
    order = Order.objects.create(
        customer=c,
        product=p_name,
        quantity=qty,
        unit_price=p_price,
        status=random.choice(STATUSES),
        created_by=random.choice(CREATED_BY),
        user=random.choice(users) if users else None
    )
    
    # Update order_date statically backwards to simulate data spread across a year
    random_days = random.randint(0, 365)
    past_date = now - timedelta(days=random_days)
    # Perform update directly over queryset to bypass auto_now_add logic
    Order.objects.filter(id=order.id).update(order_date=past_date)

print("Successfully injected sample data!")
