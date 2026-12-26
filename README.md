# ShopVault — Django E-commerce Platform

ShopVault is an Amazon-inspired online store I built with Django. It covers the usual shopping journey: browsing products, filtering search results, viewing product details, adding items to a cart, checking out, and keeping track of orders. It also includes accounts, wishlists, reviews, product questions, and a staff dashboard.

## Screenshots

### Home and catalog

![ShopVault home page](docs/screenshots/home.png)

### Product detail

![ShopVault product page](docs/screenshots/product.png)

### Shopping cart

![ShopVault cart](docs/screenshots/cart.png)

### Staff dashboard

![ShopVault staff dashboard](docs/screenshots/dashboard.png)

## What I worked on

I built the application as a working e-commerce project rather than just a set of static pages. The main pieces include:

- Guest carts stored by session and merged with a user's cart after login or registration.
- Search suggestions, categories, sorting, stock filtering, and price and rating filters.
- Product galleries, reviews, wishlists, and questions and answers.
- Saved addresses, profile editing, login protection, order history, and order details.
- Checkout validation and atomic stock updates so multiple orders cannot oversell the same product.
- A staff dashboard showing revenue, order status, recent sales, and customer activity.
- Responsive layouts, AJAX cart and wishlist actions, toast messages, and image fallbacks.

## What I learned

Building ShopVault helped me understand how the separate parts of an e-commerce application need to fit together. It gave me hands-on experience with Django models and relationships, forms, class and function views, template context, authentication, and database transactions.

I also learned how important it is to check permissions on the server instead of relying on hidden links. Order pages, account pages, address updates, and staff views all need ownership or staff checks. Finally, I got more comfortable testing critical flows and reviewing the application at phone, tablet, and desktop sizes.

## Project setup

Requires Python 3.12 or newer. From the project root, create and activate a virtual environment, install dependencies, and copy the example environment file.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` and replace `DJANGO_SECRET_KEY` with a newly generated key. Generate one with:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Keep `DJANGO_DEBUG=True` for local development. The console email backend is used in debug mode, so SMTP credentials are not needed locally. Google and GitHub login are optional; configure their environment variables only if you enable those providers.

With the virtual environment active, prepare the database, seed sample products, run tests, and start the server:

```bash
python manage.py migrate
python manage.py seed_products
python manage.py test
python manage.py runserver
```

Open `http://127.0.0.1:8000` in your browser.

## Static files and icons

Styles, JavaScript, favicons, and the PWA manifest live in `static/` and `templates/`. With the virtual environment active, collect static assets before a production deployment:

```bash
python manage.py collectstatic --noinput
```

## Main features

- Product browsing by category, search, sorting, and filters
- Detailed product pages with galleries, reviews, ratings, wishlists, and Q&A
- Guest and signed-in shopping carts
- Address validation and stock-aware checkout
- Order confirmation, status updates, and order history
- Account profile, password, and address management
- Staff analytics and Django administration

## Possible next steps

- Improve the storefront with small-screen product cards and more refined loading states.
- Add review sorting, rating breakdowns, and answer moderation.
- Add a real payment provider and order refund handling.
- Move from SQLite to PostgreSQL for a production environment.
- Add payment, inventory, and order integration tests for higher-risk paths.
