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

The project uses a local Python virtual environment stored in `.venv`. On Windows, open PowerShell in the project directory and run:

```powershell
& ".\.venv\Scripts\Activate.ps1"
pip install -r requirements.txt
```

Create a `.env` file for settings that should not be committed, including `DJANGO_SECRET_KEY` and the social login credentials if you plan to use Google or GitHub login.

## Static files and icons

Styles, JavaScript, favicons, and the PWA manifest live in `static/` and `templates/`. Before a production deployment, collect static assets with:

```powershell
& ".\.venv\Scripts\Activate.ps1"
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

## Run locally

```powershell
& ".\.venv\Scripts\Activate.ps1"
python manage.py migrate
python manage.py runserver
```

Then open `http://127.0.0.1:8000`. Demo credentials are kept separately in `OFFLINE_CREDENTIALS.txt` and are not part of the Git repository.
