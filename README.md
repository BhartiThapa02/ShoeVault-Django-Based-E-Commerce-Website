# ShoeVault - Premium Footwear E-Commerce Platform

<div align="center">

![Django](https://img.shields.io/badge/Django-4.2+-092E20?style=for-the-badge&logo=django&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-5.7+-4479A1?style=for-the-badge&logo=mysql&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![License](https://img.shields.io/badge/License-MIT-blue?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Production%20Ready-success?style=for-the-badge)
![Version](https://img.shields.io/badge/Version-1.0.0-brightgreen?style=for-the-badge)

![E-commerce](https://img.shields.io/badge/E--Commerce-Platform-FF6B6B?style=for-the-badge&logo=shopping-cart&logoColor=white)
![Responsive](https://img.shields.io/badge/Responsive-Design-4ECDC4?style=for-the-badge&logo=responsive-design&logoColor=white)
![Backend](https://img.shields.io/badge/Backend-Django%20REST-FF6B9D?style=for-the-badge&logo=server&logoColor=white)
![Frontend](https://img.shields.io/badge/Frontend-TailwindCSS-06B6D4?style=for-the-badge&logo=css3&logoColor=white)
![Database](https://img.shields.io/badge/Database-MySQL-00758F?style=for-the-badge&logo=mysql&logoColor=white)
![Code Quality](https://img.shields.io/badge/Code-Quality%20Assured-00D9FF?style=for-the-badge&logo=code-quality&logoColor=white)

</div>

---

A modern, fully-featured e-commerce Django application for selling premium footwear with premium UI/UX design.

## 🚀 Quick Start

```bash
# Clone the repository
git clone <repository-url>
cd myfirstapp_django

# Install dependencies
pip install -r requirements.txt

# Setup database (MySQL)
# Create database: CREATE DATABASE shoevault_db;

# Run migrations
python manage.py migrate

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
*Modern and responsive homepage showcasing premium footwear collection*

### 🛍️ Product Catalog
![Shop](screenshots/shop.png)
*Browse through our extensive collection of premium shoes*

### 🛒 Shopping Cart
![Cart](screenshots/cart.png)
*Seamless shopping experience with real-time cart updates*

### 👨‍💼 Admin Panel
![Admin](screenshots/admin.png)
*Premium admin interface for managing products and orders*

### 📦 Order Confirmation
![Order](screenshots/order_confirmation.png)
*Smooth checkout process with order confirmation*

> **Note**: To add screenshots, run the application and use the `take_screenshots.py` script or capture them manually. See `screenshots/README.md` for detailed instructions.

</div>

---

## ✨ Features

- 🎨 **Premium UI/UX Design** - Beautiful, modern interface built with TailwindCSS
- 🛒 **Dual Storage Cart System** - Cart data stored in both browser localStorage and MySQL database
- 👨‍💼 **Premium Admin Panel** - Custom-designed admin interface with modern styling
- 💾 **MySQL Database** - Uses MySQL with PyMySQL for robust data storage
- 📱 **Responsive Design** - Works seamlessly on all devices
- ⚡ **Real-time Cart Sync** - Automatic synchronization between localStorage and server session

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
   
   Update database credentials in `shoe_store/settings.py` if needed:
   ```python
   DATABASES = {
       'default': {
           'ENGINE': 'django.db.backends.mysql',
           'NAME': 'shoevault_db',
           'USER': 'root',
           'PASSWORD': 'your_password',  # Update this
           'HOST': 'localhost',
           'PORT': '3306',
       }
   }
   ```

4. **Run migrations**
   ```bash
   python manage.py makemigrations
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

## Key Features Explained

### Dual Storage Cart System
- Cart items are stored in browser localStorage for instant access
- Simultaneously synced with Django session for server-side processing
- Automatic synchronization every 5 seconds
- Cart persists across browser sessions

### Premium Admin Panel
- Custom-styled admin interface with gradient themes
- Modern, intuitive design
- Enhanced user experience with smooth animations
- Fully responsive admin dashboard

### Database Models
- **Category**: Product categories
- **Product**: Shoe products with details
- **Order**: Customer orders
- **OrderItem**: Individual items in orders

## Usage

### Adding Products (Admin Panel)

1. Log in to the admin panel at `/admin/`
2. Navigate to "Products" → "Add Product"
3. Fill in product details including:
   - Name, description, price
   - Category
   - Image URL (Unsplash URLs work great)
   - Stock quantity
   - Rating

### Shopping Flow

1. Browse products on the homepage
2. Click "Add to Cart" - items are saved to localStorage and session
3. View cart at `/cart/`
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
- Update database credentials in settings.py before first run
- Admin panel styling uses custom CSS in `shop/templates/admin/base_site.html`
- Cart data syncs automatically between localStorage and server

## Troubleshooting

### Database Connection Error
- Ensure MySQL server is running
- Verify database credentials in settings.py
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

