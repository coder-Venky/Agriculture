# 🌿 AgriMart — Smart Agriculture Product Marketplace

<p align="center">
  <img src="static/images/hero-farm.jpg" alt="AgriMart Banner" width="100%" style="border-radius:12px;">
</p>

<p align="center">
  <b>A full-stack Django marketplace connecting farmers directly to customers across India.</b><br>
  Buy fresh vegetables, fruits, grains, dairy and more — straight from verified farmers.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Django-5.2-green?logo=django" />
  <img src="https://img.shields.io/badge/Python-3.11-blue?logo=python" />
  <img src="https://img.shields.io/badge/MySQL-8.0-orange?logo=mysql" />
  <img src="https://img.shields.io/badge/Bootstrap-5.3-purple?logo=bootstrap" />
  <img src="https://img.shields.io/badge/License-MIT-yellow" />
</p>

---

## ✨ Features

### 🧑‍🌾 Farmer Dashboard
- Register as a farmer (admin approval required)
- Add, edit, delete products with images
- View and manage customer orders
- Revenue analytics with Chart.js graphs
- Stock management & low stock alerts

### 🛒 Customer Dashboard
- Browse 8+ product categories
- Search & filter by price, organic, category
- Add to Cart & Buy Now
- Wishlist management
- Multiple delivery addresses
- Order tracking & history
- Loyalty points system

### 🔐 Authentication
- Username/password registration & login
- **Google OAuth** (one-click Google sign-in)
- Role-based access (Farmer / Customer / Admin)
- Admin approval for farmer accounts

### 💳 Payment
- Cash on Delivery (COD)
- Razorpay Online Payment (UPI, Cards, NetBanking)

### 🎨 UI/UX
- Responsive Bootstrap 5 design
- Dark green farm-fresh color theme
- AJAX cart & wishlist (no page reload)
- Toast notifications
- Chart.js analytics

---

## 🗂️ Project Structure

```
Smart_Agriculture/
├── accounts/          # Custom User model, Auth views, Addresses
├── products/          # Products, Categories, Cart, Wishlist, Reviews
├── orders/            # Orders, Checkout, Payment, Tracking
├── farmer/            # Farmer dashboard & management
├── customer/          # Customer dashboard & views
├── notifications/     # Notification system
├── templates/         # All HTML templates
├── static/            # CSS, JS, Images
├── media/             # User uploaded files
├── smart_agriculture/ # Django settings & URLs
├── .env.example       # Environment variables template
├── requirements.txt   # Python dependencies
└── manage.py
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- MySQL 8.0+
- pip

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/smart-agriculture.git
cd smart-agriculture
```

### 2. Create & activate virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Setup environment variables
```bash
cp .env.example .env
# Edit .env with your actual values (DB password, Google OAuth keys, etc.)
```

### 5. Create MySQL database
```sql
CREATE DATABASE smart_agriculture_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 6. Run migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. Seed sample data
```bash
python manage.py seed_data
```
This creates:
| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | `admin123` |
| Farmer | `samplefarmer` | `farmer123` |
| Customer | `samplecustomer` | `customer123` |

### 8. Run the server
```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000/** 🎉

---

## 🌐 Google OAuth Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project → Enable Google OAuth API
3. Create OAuth 2.0 credentials (Web Application)
4. Add redirect URI: `http://127.0.0.1:8000/social-auth/complete/google-oauth2/`
5. Copy Client ID & Secret into `.env`

---

## 💳 Razorpay Payment Setup

1. Register at [Razorpay](https://razorpay.com/)
2. Get API keys from Dashboard → Settings → API Keys
3. Add to `.env`:
```
RAZORPAY_KEY_ID=rzp_test_xxxx
RAZORPAY_KEY_SECRET=xxxx
```

---

## 📸 Screenshots

| Homepage | Products | Farmer Dashboard |
|----------|----------|-----------------|
| Hero section with fresh farm produce | Filter sidebar with product grid | Revenue charts & order management |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django 5.2, Python 3.11 |
| Database | MySQL 8.0 |
| Frontend | Bootstrap 5, Vanilla JS |
| Auth | django-allauth, social-auth-app-django |
| Payment | Razorpay |
| Charts | Chart.js |
| Images | Pillow |
| Config | python-decouple |

---

## 📄 License

MIT License — feel free to use and modify for your projects.

---

<p align="center">Made with ❤️ for Indian Farmers 🌾</p>
