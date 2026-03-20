from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission, User
from django.contrib.contenttypes.models import ContentType
from orders.models import Order
from widgets.models import Widget


class Command(BaseCommand):
    help = 'Setup RBAC roles (Groups) and permissions'

    def handle(self, *args, **kwargs):
        # -------------------------
        # Get all relevant permissions
        # -------------------------
        order_ct = ContentType.objects.get_for_model(Order)
        widget_ct = ContentType.objects.get_for_model(Widget)

        # Built-in Django permissions for Order
        perm_view_order    = Permission.objects.get(codename='view_order',    content_type=order_ct)
        perm_add_order     = Permission.objects.get(codename='add_order',     content_type=order_ct)
        perm_change_order  = Permission.objects.get(codename='change_order',  content_type=order_ct)
        perm_delete_order  = Permission.objects.get(codename='delete_order',  content_type=order_ct)

        # Built-in Django permissions for Widget
        perm_view_widget   = Permission.objects.get(codename='view_widget',   content_type=widget_ct)
        perm_add_widget    = Permission.objects.get(codename='add_widget',    content_type=widget_ct)
        perm_change_widget = Permission.objects.get(codename='change_widget', content_type=widget_ct)
        perm_delete_widget = Permission.objects.get(codename='delete_widget', content_type=widget_ct)

        # Custom permissions from Widget.Meta
        perm_create_widget  = Permission.objects.get(codename='create_widget',  content_type=widget_ct)
        perm_edit_widget    = Permission.objects.get(codename='edit_widget',    content_type=widget_ct)
        perm_view_dashboard = Permission.objects.get(codename='view_dashboard', content_type=widget_ct)
        perm_manage_users   = Permission.objects.get(codename='manage_users',   content_type=widget_ct)

        # Custom permissions from Order.Meta
        perm_create_order = Permission.objects.get(codename='create_order', content_type=order_ct)
        perm_edit_order   = Permission.objects.get(codename='edit_order',   content_type=order_ct)

        # -------------------------
        # Create / clear Groups
        # -------------------------
        admin_group, _   = Group.objects.get_or_create(name='Admin')
        manager_group, _ = Group.objects.get_or_create(name='Dashboard Manager')
        sales_group, _   = Group.objects.get_or_create(name='Sales Executive')
        viewer_group, _  = Group.objects.get_or_create(name='Viewer')

        # clear existing
        for g in [admin_group, manager_group, sales_group, viewer_group]:
            g.permissions.clear()

        # -------------------------
        # Assign permissions
        # -------------------------

        # Admin – full control
        admin_group.permissions.set([
            perm_view_order, perm_add_order, perm_change_order, perm_delete_order,
            perm_create_order, perm_edit_order,
            perm_view_widget, perm_add_widget, perm_change_widget, perm_delete_widget,
            perm_create_widget, perm_edit_widget,
            perm_view_dashboard, perm_manage_users,
        ])

        # Dashboard Manager
        manager_group.permissions.set([
            perm_view_order,
            perm_view_widget, perm_add_widget, perm_change_widget, perm_delete_widget,
            perm_create_widget, perm_edit_widget,
            perm_view_dashboard,
        ])

        # Sales Executive
        sales_group.permissions.set([
            perm_view_order, perm_add_order, perm_change_order,
            perm_create_order, perm_edit_order,
            perm_view_dashboard,
        ])

        # Viewer
        viewer_group.permissions.set([
            perm_view_order,
            perm_view_dashboard,
        ])

        self.stdout.write(self.style.SUCCESS('✅  RBAC groups and permissions set up successfully.'))

        # -------------------------
        # Create demo users if they don't exist
        # -------------------------
        demo_users = [
            ('admin_user',   'Admin123!',   'Admin',              True),
            ('manager_user', 'Manager123!', 'Dashboard Manager',  False),
            ('sales_user',   'Sales123!',   'Sales Executive',    False),
            ('viewer_user',  'Viewer123!',  'Viewer',             False),
        ]

        for username, password, role, is_staff in demo_users:
            user, created = User.objects.get_or_create(username=username)
            if created:
                user.set_password(password)
                user.is_staff = is_staff
                user.save()
                self.stdout.write(self.style.SUCCESS(f'  Created user: {username}'))
            else:
                self.stdout.write(f'  User already exists: {username}')

            group = Group.objects.get(name=role)
            user.groups.clear()
            user.groups.add(group)

        self.stdout.write(self.style.SUCCESS('✅  Demo users created/updated.'))
