# BlogSphere — Django Blog Application
### ECU4311 Advanced Web Technology — Assignment 02

A full-featured blog application built with **Django 4.2**, featuring user authentication, CRUD operations, comments/replies, search, and Bootstrap 5 styling.

---

## Features Implemented

### ✅ User Authentication
- User **registration** with username, email, first/last name
- **Login / Logout** with Django's built-in auth system
- **Forgot Password** — email-based password reset flow
- **Change Password** — for authenticated users
- **User Profile** — edit bio, profile picture (auto-resized), location, website

### ✅ Blog Posts
- Create, Read, Update, Delete (CRUD) posts
- Only the **post author** can edit/delete their own posts (`UserPassesTestMixin`)
- **Home page** listing all posts (paginated, 6 per page)
- **Individual post pages** with full content
- **Post categorisation** — assign categories, filter by category
- **Search** — find posts by title, content, or author username
- **View counter** — increments on each post visit
- **Post images** — optional featured image upload
- Author name + creation date displayed on every post

### ✅ Comments
- **Any user** (authenticated or anonymous) can comment
- **Reply to comments** — nested one-level replies
- Displayed on individual post pages
- Anonymous users can set a display name

### ✅ Additional Features
- **View count** per post
- **Bootstrap 5** styling throughout
- Category badge links
- Author profile pages with all their posts
- Responsive design for mobile and desktop

---

## Project Structure

```
django_blog/
├── blog_project/          # Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── blog/                  # Main app
│   ├── models.py          # Post, Comment, Category, Profile
│   ├── views.py           # All views (CBV + FBV)
│   ├── forms.py           # All forms
│   ├── urls.py            # URL routing
│   ├── admin.py           # Admin config
│   ├── signals.py         # Auto-create Profile on user creation
│   └── templatetags/
│       └── blog_extras.py # Custom template filter
├── templates/
│   ├── base.html          # Base template with navbar
│   ├── blog/              # Blog templates
│   ├── registration/      # Auth templates
│   └── account/           # Profile templates
├── static/css/            # Static files
├── media/                 # Uploaded files (runtime)
├── requirements.txt
├── manage.py
└── setup.sh               # One-click setup script
```

---

## Models

### `Profile`
| Field | Type |
|-------|------|
| user | OneToOneField(User) |
| bio | TextField |
| profile_picture | ImageField |
| location | CharField |
| website | URLField |

### `Category`
| Field | Type |
|-------|------|
| name | CharField (unique) |
| slug | SlugField (unique) |
| description | TextField |

### `Post`
| Field | Type |
|-------|------|
| title | CharField |
| content | TextField |
| author | ForeignKey(User) |
| category | ForeignKey(Category) |
| created_at | DateTimeField (auto) |
| updated_at | DateTimeField (auto) |
| views | PositiveIntegerField |
| image | ImageField (optional) |

### `Comment`
| Field | Type |
|-------|------|
| post | ForeignKey(Post) |
| author | ForeignKey(User, nullable) |
| anonymous_name | CharField |
| content | TextField |
| created_at | DateTimeField (auto) |
| parent | ForeignKey(self, nullable) — for replies |

---

## Setup Instructions

### Option A: Automated (recommended)
```bash
cd django_blog
chmod +x setup.sh
./setup.sh
```

### Option B: Manual
```bash
# 1. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run migrations
python manage.py makemigrations
python manage.py migrate

# 4. Create categories (optional seed data)
python manage.py shell -c "
from blog.models import Category
from django.utils.text import slugify
for name in ['Technology','Travel','Food','Lifestyle','Science']:
    Category.objects.get_or_create(name=name, defaults={'slug': slugify(name)})
"

# 5. Create admin user
python manage.py createsuperuser

# 6. Start server
python manage.py runserver
```

Visit **http://127.0.0.1:8000** in your browser.

---

## URLs

| URL | View | Description |
|-----|------|-------------|
| `/` | `PostListView` | Home — all posts |
| `/post/new/` | `PostCreateView` | Create post (auth required) |
| `/post/<pk>/` | `post_detail` | View a post |
| `/post/<pk>/edit/` | `PostUpdateView` | Edit post (author only) |
| `/post/<pk>/delete/` | `PostDeleteView` | Delete post (author only) |
| `/category/<slug>/` | `CategoryPostsView` | Posts by category |
| `/search/?query=` | `search_posts` | Search results |
| `/register/` | `register` | User registration |
| `/accounts/login/` | Django auth | Login |
| `/accounts/logout/` | Django auth | Logout |
| `/profile/` | `profile` | Edit own profile |
| `/author/<username>/` | `author_profile` | View author's public page |
| `/password-reset/` | Django auth | Forgot password |

---

## Technologies Used
- **Django 4.2** — web framework
- **SQLite** — database (default for development)
- **Pillow** — image processing for profile pictures
- **Bootstrap 5** — responsive UI
- **Bootstrap Icons** — icon library
