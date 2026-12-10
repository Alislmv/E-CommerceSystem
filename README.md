# E-Commerce Management System

Web-based e-commerce management application built with Python, OOP and JSON
files. Products, categories, users, carts and orders are saved under `database/`
and remain available after exit. The `database/` folder must exist before
running the application.

## Features

- Customer registration and login with salted PBKDF2 password hashes.
- Separate admin and customer registration; customer signup always creates a customer.
- Sample categories and products are included; admins can manage them or add more.
- Product and category management with validation and soft deactivation.
- Customer product browsing, case-insensitive search and price/category filters.
- Persistent shopping carts, stock checks and checkout.
- Order history, ownership checks, allowed status transitions and cancellation.
- Customer blocking, profile updates and admin dashboard statistics.
- Generic JSON repository handles missing and empty database files.

## Project structure

```text
main.py
database/        JSON data files
exceptions/      Application exceptions
models/          User, product, category, cart and order models
repositories/    JSON repository
services/        Authentication and business logic
utils/           Validation, IDs, timestamps and password hashing
```

## Requirements and running

Use Python 3.10 or later. Install the dependencies from the project root:

```powershell
python -m pip install -r requirements.txt
```

Run the Gradio storefront. The terminal prints its local URL:

```powershell
python main.py
```

The website begins with a choice between **Administrator** and **Customer**.
Choose **Register** to create an administrator or customer account, then use
the same email and password to sign in. The catalog includes sample products
and categories. Admins can create more categories and products. Passwords are
never stored as plain text, and customer registration always assigns the
`customer` role.

## Main operations

Admins can create and manage products and categories, review and update orders,
manage customers, block or unblock customer accounts, and view dashboard statistics.
Products referenced by orders are deactivated rather than physically removed.

Customers can browse, search and filter active products, manage a persistent
cart, place orders, review their own orders, cancel eligible orders, update
their profile and change their password.

Checkout rechecks all product stock before changing inventory. Order items keep
the product name and unit-price snapshot from the time of purchase. Cancelling a
Pending or Confirmed order restores its stock once.

## Validation and security

- Python identifiers use camelCase; persisted JSON field names stay unchanged
  for compatibility.
- Passwords require at least eight characters, including uppercase, lowercase
  and a digit; they are hashed with PBKDF2-HMAC-SHA256 and a random salt.
- Customer registration always creates a Customer. Administrator registration
  creates an Admin account.
- Service methods enforce admin/customer permissions, including ownership of
  carts and orders.
- Product names, prices, stock, categories, quantities and shipping addresses
  are validated before persistence.
- Expected validation, authorization, inventory and persistence errors are
  reported without silently ignoring them.

## Verification scenarios

The service workflow was checked against temporary JSON files:

- Sample products and categories load from the JSON database files.
- Registration/login, duplicate-email rejection and password-hash persistence.
- Admin-only product creation and customer authorization rejection.
- Repeated cart additions, stock-limit rejection, checkout stock deduction and
  cart clearing.
- Order price snapshots, customer ownership checks and stock restoration on
  cancellation; repeated cancellation is rejected.
- Blocked customers cannot log in.

To exercise the application, run `python main.py`, create an admin, register a
customer, then test product browsing, cart checkout and order management from
the corresponding role panels.
