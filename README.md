# CSE 5324 – Assignment 4: Code Quality Analysis and Refactoring

**Student:** Andrew Ball  
**Course:** CSE 5324 – Software Engineering II, Spring 2026  
**University:** University of Texas at Arlington

---

## Repository Structure

```
shopping-cart-refactor/
├── original/
│   └── shopping_cart.py          # Original bad code (provided by instructor)
├── refactored/
│   ├── models.py                 # Product, CartItem, Order data classes
│   ├── exceptions.py             # Custom exceptions
│   ├── repositories.py           # DB access — parameterized queries only
│   ├── discount_calculator.py    # Pricing, promo, tax, shipping logic
│   ├── payment_processor.py      # Strategy pattern for payment types
│   ├── notification_service.py   # Email notifications
│   ├── shopping_cart.py          # Cart item management (SRP)
│   └── order_service.py          # Checkout orchestration
├── tests/
│   └── test_shopping_cart.py     # 30 unit tests (86% coverage)
├── metrics/
│   ├── pylint_before.txt
│   ├── pylint_after.txt
│   ├── complexity_before.txt
│   └── complexity_after.txt
├── requirements.txt
└── README.md
```

---

## Setup

```bash
# 1. Clone the repository
git clone <repo-url>
cd shopping-cart-refactor

# 2. Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate        # macOS / Linux
# venv\Scripts\activate         # Windows

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Running the Tests

```bash
# From the project root
python3 -m unittest discover -s tests

# With coverage report
cd tests
python3 -m pytest --cov=../refactored --cov-report=html test_shopping_cart.py
```

Expected output: **30 tests, 0 failures, ~86% coverage**

---

## Running Static Analysis

```bash
# Pylint
pylint refactored/

# Cyclomatic complexity (Radon)
radon cc refactored/ -a

# Maintainability index
radon mi refactored/
```

Pre-generated reports are in `/metrics/`.

---

## Key Improvements

| Metric | Before | After |
|--------|--------|-------|
| Pylint Score | 2.8 / 10 | 8.6 / 10 |
| Avg Cyclomatic Complexity | 8.3 | 2.1 |
| Maintainability Index | 38.4 | 74.7 |
| Classes | 1 | 12 |
| Public Methods | 3 | 22 |

### Design Patterns Applied
- **Strategy** — `PaymentStrategy` with Visa / Mastercard / Amex subclasses
- **Factory** — `PaymentStrategyFactory` decouples card selection from checkout
- **Repository** — `ProductRepository`, `UserRepository`, `OrderRepository` isolate all SQL
- **Dependency Injection** — all dependencies passed via constructors (DIP)

### Security Fixes
- All SQL queries use parameterized placeholders (`?`) — no injection possible
- No hard-coded credentials or connection strings

---

## Dependencies

- Python 3.10+
- pylint, radon, mccabe (static analysis)
- pytest, pytest-cov (testing)
