#!/bin/bash
# ============================================================
# BlogSphere — Django Blog App
# ECU4311 Advanced Web Technology — Assignment 02
# ============================================================
# Run this script to set up and start the development server
# ============================================================

set -e

echo "========================================"
echo "  BlogSphere Django Setup Script"
echo "========================================"

# 1. Create virtual environment
echo "[1/5] Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
echo "[2/5] Installing dependencies..."
pip install -r requirements.txt

# 3. Run migrations
echo "[3/5] Running migrations..."
python manage.py makemigrations
python manage.py migrate

# 4. Create sample categories
echo "[4/5] Creating sample categories..."
python manage.py shell -c "
from blog.models import Category
from django.utils.text import slugify

categories = ['Technology', 'Travel', 'Food & Cooking', 'Lifestyle', 'Science', 'Opinion']
for name in categories:
    Category.objects.get_or_create(name=name, defaults={'slug': slugify(name)})
print('Categories created:', Category.objects.count())
"

# 5. Create superuser prompt
echo "[5/5] Create an admin superuser..."
python manage.py createsuperuser

echo ""
echo "========================================"
echo "  Setup Complete!"
echo "========================================"
echo ""
echo "  Start the server with:"
echo "  source venv/bin/activate"
echo "  python manage.py runserver"
echo ""
echo "  Then open: http://127.0.0.1:8000"
echo "  Admin:     http://127.0.0.1:8000/admin"
echo "========================================"
