"""
Management command to seed the database with sample data.
Run: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from products.models import Category, Product
from accounts.models import FarmerProfile, CustomerProfile
import random

User = get_user_model()

CATEGORIES = [
    {'name': 'Vegetables', 'slug': 'vegetables', 'icon': 'bi bi-flower2'},
    {'name': 'Fruits', 'slug': 'fruits', 'icon': 'bi bi-apple'},
    {'name': 'Grains & Cereals', 'slug': 'grains', 'icon': 'bi bi-grain'},
    {'name': 'Pulses & Legumes', 'slug': 'pulses', 'icon': 'bi bi-circle-fill'},
    {'name': 'Dairy Products', 'slug': 'dairy', 'icon': 'bi bi-droplet'},
    {'name': 'Spices & Herbs', 'slug': 'spices', 'icon': 'bi bi-stars'},
    {'name': 'Dry Fruits', 'slug': 'dry-fruits', 'icon': 'bi bi-tree'},
    {'name': 'Organic Products', 'slug': 'organic', 'icon': 'bi bi-leaf'},
]

PRODUCTS_DATA = [
    {'name': 'Fresh Tomatoes', 'category': 'vegetables', 'price': 40, 'unit': 'kg', 'stock': 500, 'organic': True, 'featured': True},
    {'name': 'Green Spinach', 'category': 'vegetables', 'price': 25, 'unit': 'bundle', 'stock': 200, 'organic': True, 'featured': False},
    {'name': 'Alphonso Mangoes', 'category': 'fruits', 'price': 350, 'unit': 'dozen', 'stock': 100, 'organic': False, 'featured': True, 'seasonal': True},
    {'name': 'Basmati Rice', 'category': 'grains', 'price': 85, 'unit': 'kg', 'stock': 1000, 'organic': False, 'featured': True},
    {'name': 'Toor Dal', 'category': 'pulses', 'price': 120, 'unit': 'kg', 'stock': 500, 'organic': False, 'featured': False},
    {'name': 'Pure Cow Ghee', 'category': 'dairy', 'price': 650, 'unit': 'l', 'stock': 50, 'organic': True, 'featured': True},
    {'name': 'Organic Turmeric', 'category': 'spices', 'price': 180, 'unit': 'kg', 'stock': 200, 'organic': True, 'featured': False},
    {'name': 'Cashews Premium', 'category': 'dry-fruits', 'price': 850, 'unit': 'kg', 'stock': 100, 'organic': False, 'featured': True},
    {'name': 'Fresh Carrots', 'category': 'vegetables', 'price': 35, 'unit': 'kg', 'stock': 300, 'organic': True, 'featured': False},
    {'name': 'Watermelon', 'category': 'fruits', 'price': 20, 'unit': 'kg', 'stock': 200, 'organic': False, 'featured': False, 'seasonal': True},
    {'name': 'Wheat Flour (Atta)', 'category': 'grains', 'price': 45, 'unit': 'kg', 'stock': 2000, 'organic': False, 'featured': True},
    {'name': 'Fresh Milk', 'category': 'dairy', 'price': 55, 'unit': 'l', 'stock': 200, 'organic': True, 'featured': False},
    {'name': 'Green Chillies', 'category': 'vegetables', 'price': 60, 'unit': 'kg', 'stock': 150, 'organic': False, 'featured': False},
    {'name': 'Banana (Nendran)', 'category': 'fruits', 'price': 80, 'unit': 'dozen', 'stock': 150, 'organic': True, 'featured': True},
    {'name': 'Chana Dal', 'category': 'pulses', 'price': 100, 'unit': 'kg', 'stock': 400, 'organic': False, 'featured': False},
    {'name': 'Black Pepper', 'category': 'spices', 'price': 700, 'unit': 'kg', 'stock': 80, 'organic': True, 'featured': False},
]


class Command(BaseCommand):
    help = 'Seed database with sample data'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding database...')

        # Create categories
        for cat_data in CATEGORIES:
            cat, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={'name': cat_data['name'], 'icon': cat_data.get('icon', ''), 'is_active': True}
            )
            if created:
                self.stdout.write(f'  Created category: {cat.name}')

        # Create sample farmer
        farmer_user, created = User.objects.get_or_create(
            username='samplefarmer',
            defaults={
                'email': 'farmer@agrimart.in',
                'first_name': 'Rajesh',
                'last_name': 'Kumar',
                'role': 'farmer',
                'is_approved': True,
            }
        )
        if created:
            farmer_user.set_password('farmer123')
            farmer_user.save()
            FarmerProfile.objects.create(
                user=farmer_user,
                farm_name='Green Valley Farm',
                farm_location='Punjab, India',
                farm_size='50 acres',
                description='Organic farm producing fresh vegetables and grains.',
                is_verified=True,
            )
            self.stdout.write('  Created sample farmer: samplefarmer / farmer123')

        # Create sample customer
        customer_user, created = User.objects.get_or_create(
            username='samplecustomer',
            defaults={
                'email': 'customer@agrimart.in',
                'first_name': 'Priya',
                'last_name': 'Sharma',
                'role': 'customer',
            }
        )
        if created:
            customer_user.set_password('customer123')
            customer_user.save()
            CustomerProfile.objects.create(user=customer_user)
            self.stdout.write('  Created sample customer: samplecustomer / customer123')

        # Create products
        cat_map = {c.slug: c for c in Category.objects.all()}
        for pd in PRODUCTS_DATA:
            cat = cat_map.get(pd['category'])
            if not cat:
                continue
            import uuid, re
            raw_slug = pd['name'].lower().replace(' ', '-').replace('(', '').replace(')', '').replace('&', '')
            raw_slug = re.sub(r'-+', '-', raw_slug).strip('-')
            slug = raw_slug + '-' + str(uuid.uuid4())[:6]

            product, created = Product.objects.get_or_create(
                name=pd['name'],
                farmer=farmer_user,
                defaults={
                    'category': cat,
                    'description': f"Fresh {pd['name']} sourced directly from our farm. Guaranteed quality and freshness.",
                    'price': pd['price'],
                    'quantity': 1,
                    'unit': pd['unit'],
                    'stock': pd['stock'],
                    'status': 'available',
                    'is_organic': pd.get('organic', False),
                    'is_featured': pd.get('featured', False),
                    'is_seasonal': pd.get('seasonal', False),
                    'slug': slug,
                }
            )
            if created:
                self.stdout.write(f'  Created product: {product.name}')

        # Create superuser if not exists
        if not User.objects.filter(is_superuser=True).exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@agrimart.in',
                password='admin123',
                role='admin',
            )
            self.stdout.write('  Created admin: admin / admin123')

        self.stdout.write(self.style.SUCCESS('Database seeded successfully!'))
        self.stdout.write('')
        self.stdout.write('Login credentials:')
        self.stdout.write('  Admin:    admin / admin123')
        self.stdout.write('  Farmer:   samplefarmer / farmer123')
        self.stdout.write('  Customer: samplecustomer / customer123')
