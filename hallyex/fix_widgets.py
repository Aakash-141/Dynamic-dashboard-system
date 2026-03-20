import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'halleyx_dashboard.settings')
django.setup()

from widgets.models import Widget

tables = Widget.objects.filter(widget_type='TABLE').order_by('id')
print("TABLE Widgets found:")
for t in tables:
    print(f"ID: {t.id}, Title: {t.title}")

if tables.count() > 1:
    print(f"\nFound {tables.count()} TABLE widgets. Keeping the first one and deleting the rest.")
    for t in tables[1:]:
        print(f"Deleting ID {t.id}: {t.title}")
        t.delete()
else:
    print("\nNo duplicates found.")
