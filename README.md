# 🛒 ProductIntel — E-Commerce Product Intelligence Platform

A production-quality web-based platform that scrapes product data from e-commerce websites, stores it in a database, provides powerful search and filtering, generates analytics and visualizations, and presents everything through a modern dark-mode SaaS dashboard.

Built with **Python**, **Flask**, **SQLAlchemy**, **BeautifulSoup**, **Pandas**, **Matplotlib**, and **Chart.js**.

---

## ✨ Recent Updates

- **Dependencies & Deprecations:** Fully updated data access layer to use the SQLAlchemy 2.0 native API (`session.get()`). Handled Pandas FutureWarnings for categorical grouping (`observed=False`).
- **Code Quality:** Configured tests to run cleanly in-memory. Fixed all PEP8 violations and trailing whitespaces across the codebase using `flake8` and `autopep8`.
- **Testing:** 100% pass rate in the pytest suite with absolutely zero warnings!

---

## ✨ Features

### 🔍 Web Scraping Engine
- Reusable abstract scraper architecture (easily extendable to new sites)
- Targets [webscraper.io](https://webscraper.io/test-sites/e-commerce/static) e-commerce test site
- Extracts: title, price, rating, reviews, description, image, brand, category
- Automatic pagination handling
- Retry logic with exponential backoff
- User-agent rotation
- Data validation and cleaning
- Duplicate detection
- USD → INR conversion

### 🗄️ Database Layer
- SQLAlchemy ORM with SQLite (PostgreSQL-ready)
- Product, PriceHistory, and ScrapeLog models
- Composite indexes for fast queries
- Price change tracking for trend analysis
- Bulk upsert with duplicate handling

### 🔎 Search & Filtering
- Partial keyword search across title, description, and brand
- Filter by category, brand, price range, rating
- AJAX live search with debounce
- Sorting by price, rating, name, reviews, newest
- Paginated results

### 📊 Analytics Engine
- **Interactive Charts** (Chart.js): Price distribution, rating distribution, category pricing, brand comparison, review distribution
- **Export-Quality Charts** (Matplotlib/Seaborn): Downloadable dark-themed PNGs
- **Auto-Generated Insights**: Key statistics and text insights
- **Top Products Tables**: Top rated, most expensive, most reviewed

### 📤 Data Export
- CSV export with filters
- Excel (.xlsx) export with auto-fitted columns
- One-click download

### 🎨 Premium Dashboard UI
- Dark mode default with light mode toggle
- Sidebar navigation (Linear/Notion-inspired)
- Glassmorphism cards with hover animations
- Responsive design (mobile-first)
- Bootstrap 5 + Inter font
- Custom CSS design system
- Smooth transitions and micro-animations

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3.12+, Flask 3.1, SQLAlchemy 2.0 |
| **Database** | SQLite (upgradeable to PostgreSQL) |
| **Scraping** | Requests, BeautifulSoup4, lxml |
| **Analytics** | Pandas, NumPy, Matplotlib, Seaborn |
| **Frontend** | HTML5, CSS3, JavaScript, Bootstrap 5, Chart.js |
| **Fonts** | Inter (Google Fonts) |
| **Icons** | Bootstrap Icons |

---

## 📁 Project Structure

```
project/
├── app.py                      # Flask entry point
├── config.py                   # Configuration
├── requirements.txt            # Dependencies
├── README.md                   # This file
│
├── scraper/
│   ├── base_scraper.py         # Abstract base with retries & pagination
│   ├── ecommerce_scraper.py    # WebScraper.io parser
│   └── validators.py           # Data validation & cleaning
│
├── database/
│   ├── db.py                   # SQLAlchemy engine & sessions
│   ├── models.py               # ORM models (Product, PriceHistory, ScrapeLog)
│   └── repository.py           # Data access layer (CRUD, search, aggregations)
│
├── analytics/
│   ├── statistics.py           # Pandas aggregations for dashboard
│   ├── visualizations.py       # Matplotlib/Seaborn chart generation
│   └── insights.py             # Auto-generated text insights
│
├── routes/
│   ├── home.py                 # Dashboard home
│   ├── products.py             # Product listing & detail
│   ├── search.py               # Search with AJAX
│   ├── analytics_routes.py     # Analytics dashboard
│   ├── scraper_routes.py       # Scraper controls
│   └── export.py               # CSV/Excel export
│
├── templates/                  # Jinja2 HTML templates
├── static/
│   ├── css/style.css           # Complete design system
│   ├── js/main.js              # Frontend logic
│   └── charts/                 # Generated Matplotlib charts
│
├── exports/                    # Downloaded CSV/Excel files
├── logs/                       # Application logs
└── data/                       # SQLite database
```

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.12+
- pip

### Steps

1. **Clone the repository**
   ```bash
   cd "task-1 scraping"
   ```

2. **Create a virtual environment** (recommended)
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   # source venv/bin/activate   # macOS/Linux
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open in browser**
   ```
   http://127.0.0.1:5000
   ```

6. **Scrape data**
   - Navigate to **Scraper** in the sidebar
   - Select categories and click **Start Scraping**
   - Wait 1–3 minutes for data to populate

---

## 📸 Screenshots

### Dashboard
> The main dashboard shows KPI cards, quick actions, and recent scrape activity.

### Products
> Browse products in a responsive card grid with filters and sorting.

### Analytics
> Interactive Chart.js charts with auto-generated insights and downloadable Matplotlib charts.

### Scraper
> Control the web scraper with category selection and view scrape history.

### Search
> AJAX-powered live search with filter controls.

---

## 🏗️ Architecture

### Design Principles
- **SOLID Principles** — Single responsibility, open-closed, dependency inversion
- **Separation of Concerns** — Scraper, database, analytics, and routes are fully isolated
- **Repository Pattern** — Data access is abstracted behind ProductRepository
- **Strategy Pattern** — BaseScraper allows adding new scrapers without modifying existing code
- **Type Hints** — Full type annotations throughout
- **Comprehensive Logging** — Structured logging with file and console output

### Data Flow
```
WebScraper.io → Scraper → Validators → Repository → SQLite
                                                         ↓
Dashboard ← Templates ← Routes ← Analytics ← Repository
```

---

## 📄 License

This project is built for educational and portfolio purposes.

---

## 👤 Author

Built as a demonstration of Python, Data Engineering, Web Scraping, Data Analysis, and Full-Stack development skills.
