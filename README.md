# ShoeVault - Premium Footwear E-Commerce Platform

<div align="center">

![Django](https://img.shields.io/badge/Django-4.2+-092E20?style=for-the-badge&logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-5.7+-4479A1?style=for-the-badge&logo=mysql&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)
![Version](https://img.shields.io/badge/Version-2.0.0-brightgreen?style=for-the-badge)
![E-commerce](https://img.shields.io/badge/E--Commerce-Platform-FF6B6B?style=for-the-badge&logo=shopping-cart&logoColor=white)
![Responsive](https://img.shields.io/badge/Responsive-Design-4ECDC4?style=for-the-badge&logo=responsive-design&logoColor=white)
![Frontend](https://img.shields.io/badge/Frontend-TailwindCSS-06B6D4?style=for-the-badge&logo=css3&logoColor=white)
![Database](https://img.shields.io/badge/Database-MySQL-00758F?style=for-the-badge&logo=mysql&logoColor=white)
![Code Quality](https://img.shields.io/badge/Code-Quality%20Assured-00D9FF?style=for-the-badge&logo=code-quality&logoColor=white)

</div>

---

A modern, fully-featured e-commerce Django application for selling premium footwear with premium UI/UX design.

## 🚀 Quick Start

```bash
# Clone the repository
git clone https://github.com/BhartiThapa02/ShoeVault-Django-Based-E-Commerce-Website.git
cd ShoeVault-Django-Based-E-Commerce-Website

# Install dependencies
pip install -r requirements.txt

# Settings: copy the example, then add a secret key and your MySQL password
cp .env.example .env      # Windows: copy .env.example .env

# Setup database (MySQL)
# Create database: CREATE DATABASE shoevault_db;

# Run migrations
python manage.py migrate

# Optional: add 12 sample shoes
python manage.py add_sample_products

# Create superuser
python manage.py createsuperuser

# Run server
python manage.py runserver
```

<div align="center">

[![Get Started](https://img.shields.io/badge/Get-Started-brightgreen?style=for-the-badge&logo=rocket&logoColor=white)](#installation)
[![Documentation](https://img.shields.io/badge/Documentation-Available-blue?style=for-the-badge&logo=read-the-docs&logoColor=white)](#)
[![Contributions](https://img.shields.io/badge/Contributions-Welcome-success?style=for-the-badge&logo=github&logoColor=white)](https://github.com)

</div>

---

## 📸 Screenshots

<div align="center">

### 🏠 Homepage

![Homepage](screenshots/homepage.png)
_Modern and responsive homepage showcasing premium footwear collection_

### 🛍️ Product Catalog

![Shop](screenshots/shop.png)
_Browse through our extensive collection of premium shoes_

### 🛒 Shopping Cart

![Cart](screenshots/cart.png)
_Seamless shopping experience with real-time cart updates_

### 👨‍💼 Admin Panel

![Admin](screenshots/admin.png)
_Premium admin interface for managing products and orders_

### 📦 Order Confirmation

![Order](screenshots/order_confirmation.png)
_Checkout with order confirmation_

</div>

---

## ✨ Features

- 🎨 **Bold storefront** - Black, white and orange design built with TailwindCSS
- 👟 **Hero slider** - Full-width photo slides, edited under "Hero slides" in the admin panel
- 🔎 **Search, sorting and filters** - By category, UK size, price and brand
- 📏 **Sizes with stock** - Each size has its own stock, plus a size guide
- 🛒 **Slide-in cart** - Kept in the Django session, with a copy in the browser that refills it when the session expires
- 📦 **Safe checkout** - Takes stock once, checks the phone number and pincode, and keeps order pages private
- 👨‍💼 **Admin panel** - Products, sizes, photos, sales, orders and contact messages
- 📱 **Responsive** - Works on phones, tablets and computers

## Requirements

- Python 3.8+
- MySQL Server 5.7+ or MariaDB 10.2+
- pip

## Installation

1. **Clone the repository or navigate to the project directory**

   ```bash
   cd myfirstapp_django
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure MySQL Database**

   Create a MySQL database:

   ```sql
   CREATE DATABASE shoevault_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

   Copy `.env.example` to `.env`, then fill in `SECRET_KEY` and your MySQL details.
   The `.env` file is ignored by Git, so your passwords stay on your computer.

4. **Run migrations**

   ```bash
   python manage.py migrate
   ```

5. **Create superuser (for admin access)**

   ```bash
   python manage.py createsuperuser
   ```

6. **Run the development server**

   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Frontend: http://127.0.0.1:8000/
   - Admin Panel: http://127.0.0.1:8000/admin/

## Project Structure

```
myfirstapp_django/
├── shop/                    # Main application
│   ├── templates/
│   │   ├── shop/           # Frontend templates
│   │   └── admin/          # Admin panel templates
│   ├── models.py           # Database models
│   ├── views.py            # View functions
│   ├── urls.py             # URL routing
│   └── admin.py            # Admin configuration
├── shoe_store/             # Project settings
│   ├── settings.py         # Django settings
│   └── urls.py             # Main URL configuration
└── requirements.txt        # Python dependencies
```

## Updating from version 1

Your products, prices and orders are kept.

```bash
mysqldump -u root -p shoevault_db > backup.sql   # backup first
pip install -r requirements.txt
python manage.py migrate                          # adds brands and UK sizes 6 to 11
python manage.py add_sample_products              # optional: corrects the sample photos
```

Each product's stock is divided between the sizes. Enter your real numbers in the admin panel.

## Changing the design

The compiled stylesheet is included, so you only need Node.js when you change the design.

```bash
npm install
npm run build     # or: npm run watch
```

- Colours: `tailwind.config.js`
- Styles: `shop/styles/site.css` (do not edit `shop/static/css/site.css`, it is generated)
- Cart and menus: `shop/static/js/shop.js`
- Delivery fee and free delivery limit: the top of `shop/cart.py`

## Tests

```bash
python manage.py test shop
```

## Going live

1. In `.env` set `DEBUG=False`, a new `SECRET_KEY`, `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS`.
2. Run `python manage.py migrate` and `python manage.py collectstatic`.
3. Use HTTPS. The site redirects to `https://` when `DEBUG=False`.

## Usage

### Adding Products (Admin Panel)

1. Log in to the admin panel at `/admin/`
2. Navigate to "Products" → "Add Product"
3. Fill in product details including:
   - Name, description, price
   - Category
   - Main photo URL and extra photos (Unsplash URLs work great)
   - UK sizes and the stock of each size
   - Original price, only for a real sale
   - Rating

### Changing the Homepage Slider (Admin Panel)

Open "Hero slides" to change the photo, headline, button, order and text side. Use wide photos.

### Shopping Flow

1. Browse products on the homepage
2. Click "Add to cart" and choose a UK size
3. Check the slide-in cart, or open `/cart/`
4. Proceed to checkout
5. Fill in shipping details
6. Place order (Cash on Delivery)
7. Receive order confirmation

## Technology Stack

- **Backend**: Django 4.2+
- **Database**: MySQL with PyMySQL
- **Frontend**: HTML5, TailwindCSS, JavaScript
- **Storage**: Browser localStorage + Django sessions

## Notes

- Make sure MySQL server is running before starting the Django server
- Update database credentials in `.env` before first run
- Admin panel styling is in `shop/static/css/admin.css`
- Cart data syncs automatically between localStorage and server

## Troubleshooting

### Database Connection Error

- Ensure MySQL server is running
- Verify the database details in `.env`
- Make sure the database exists

### Import Error (pymysql)

- Run: `pip install pymysql`
- Ensure `pymysql` is in requirements.txt

### Template Not Found

- Ensure templates directory is named `templates` (not `templataes`)
- Check `TEMPLATES` configuration in settings.py

### Admin Login Issues

If you're unable to log in to the admin panel:

1. **Reset your password:**

   ```bash
   python reset_admin_password.py
   ```

2. **Create a new superuser:**

   ```bash
   python manage.py createsuperuser
   ```

3. **Check existing users:**

   ```bash
   python fix_admin.py
   ```

4. **Common fixes:**
   - Clear browser cookies for `127.0.0.1:8000`
   - Use `127.0.0.1:8000/admin/` instead of `localhost`
   - Make sure user is active and has superuser privileges

For detailed troubleshooting, see [ADMIN_LOGIN_TROUBLESHOOTING.md](ADMIN_LOGIN_TROUBLESHOOTING.md)

## License

This project is for educational/demonstration purposes.
