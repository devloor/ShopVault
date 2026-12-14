# ShopVault — Django E-commerce Platform

A professional, Amazon-inspired e-commerce platform built with Django. It includes catalog browsing, search and filtering, product details, guest and authenticated carts, checkout, order tracking, wishlists, reviews, Q&A, account management, and staff analytics.

## Screenshots

### Home and catalog

![ShopVault home page](docs/screenshots/home.png)

### Product detail

![ShopVault product page](docs/screenshots/product.png)

### Shopping cart

![ShopVault cart](docs/screenshots/cart.png)

### Staff analytics dashboard

![ShopVault staff dashboard](docs/screenshots/dashboard.png)

## What I built / what I learned

### What I built
- A complete Django e-commerce flow from product discovery through checkout and order confirmation.
- Session-based guest carts with automatic merging into authenticated user carts.
- Stock-aware cart and checkout logic using database transactions and row locking.
- User profiles, saved addresses, password changes, wishlists, reviews, and product Q&A.
- Search suggestions, category filtering, price/rating filters, sorting, and pagination.
- Staff-only analytics for revenue, order status, top products, recent orders, and customer growth.
- A responsive storefront, AJAX interactions, toast notifications, and reusable image fallbacks.

### What I learned
- How to design Django apps around clear ownership between accounts, products, cart, and orders.
- How to protect sensitive routes and objects with authentication, staff checks, CSRF, and ownership filtering.
- How transactions and `select_for_update()` help prevent overselling under concurrent checkout.
- How context processors, template inheritance, and Django forms support maintainable server-rendered UI.
- How to test login security, cart merging, checkout stock validation, and IDOR protection.
- How to balance polished visual design with responsive behavior across phone, tablet, and desktop sizes.

## Project Structure

- `apps.accounts` - user authentication, registration, profile, address management, order history
- `apps.core` - home page, product pages, search, categories, wishlist, review and Q&A pages, static marketing pages
- `apps.products` - product and category models, reviews, wishlist, product images, questions and answers
- `apps.cart` - shopping cart management for anonymous/session users and logged-in users
- `apps.orders` - checkout flow, order creation, order confirmation and order status tracking
- `config` - Django project settings, URLs, and WSGI/ASGI configuration

## Virtual Environment

- The Python virtual environment is located in `.venv`
- Activate it on Windows PowerShell and install dependencies:

```powershell
& ".\.venv\Scripts\Activate.ps1"
pip install -r requirements.txt
```

- The `.env` file is used to store sensitive configuration such as `DJANGO_SECRET_KEY`, social auth credentials, and other environment variables.

## Static Assets & Favicon

- Static files are served from the `static/` directory and collected to `staticfiles/` for deployment.
- `static/css/app.css` now contains the main site styling previously embedded inside `templates/base.html`.
- `static/favicon.svg` is configured in `templates/base.html` and now loads as the site favicon.
- A PWA manifest is available at `static/site.webmanifest` for improved mobile support.
- `static/favicon.png` is available as a PNG fallback favicon.
- `static/apple-touch-icon.png` is available for Apple touch homescreen icon support.

## Deployment note

For production, run:

```powershell
& ".\.venv\Scripts\Activate.ps1"
python manage.py collectstatic --noinput
```

Then serve the collected files from the `staticfiles/` directory via your web server.

## Key Features

- Product listing and category browsing
- Search with filters and sort options
- Product detail pages with reviews, gallery images, wishlist, and Q&A
- Cart add/update/remove
- Checkout with stock validation and atomic order processing
- User registration, login, profile editing, address book, order history
- Admin-friendly static pages and staff dashboard hooks

## Suggested Improvements

### Improve the front-end experience
- Add Ajax-based add-to-cart functionality
- Add Ajax-based wishlist toggling
- Add product review sorting/filtering on product pages
- Add search autocomplete or suggestions

### Consider stronger Amazon-style data
- Add more product metadata (brand, features, specs, ratings breakdown)
- Support multiple image thumbnails / gallery view for each product
- Enhance category faceting for richer filter navigation

## Run the Project

```powershell
& ".\.venv\Scripts\Activate.ps1"
python manage.py migrate
python manage.py runserver
```

> Note: Ensure `.env` contains the required variables before running the project.
