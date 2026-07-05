"""
E-Commerce Product Intelligence Platform
=========================================

Flask application entry point.

Registers all blueprints, initializes the database,
configures logging, and starts the development server.
"""

import logging
import sys

from flask import Flask, render_template
from flask_wtf.csrf import CSRFProtect
from flask_talisman import Talisman

from config import Config


def create_app() -> Flask:
    """
    Application factory.

    Creates and configures the Flask app, registers blueprints,
    sets up the database, and configures logging.
    """
    # ── Initialize Flask ──────────────────────────────────────────────
    app = Flask(
        __name__,
        template_folder=str(Config.TEMPLATES_DIR),
        static_folder=str(Config.STATIC_DIR),
    )
    app.secret_key = Config.SECRET_KEY
    app.config["DEBUG"] = Config.DEBUG

    # ── Configure Security ────────────────────────────────────────────
    csrf = CSRFProtect()
    csrf.init_app(app)

    csp = {
        'default-src': ["'self'"],
        'script-src': ["'self'", "https://cdn.jsdelivr.net", "https://cdn.tailwindcss.com", "'unsafe-inline'", "'unsafe-eval'"],
        'style-src': ["'self'", "https://cdn.jsdelivr.net", "https://fonts.googleapis.com", "'unsafe-inline'"],
        'font-src': ["'self'", "https://fonts.gstatic.com", "https://cdn.jsdelivr.net"],
        'img-src': ["'self'", "data:", "https://webscraper.io"]
    }
    # Allow inline scripts/styles for Bootstrap/ChartJS and disable HTTPS redirect for local dev
    Talisman(app, content_security_policy=csp, force_https=not Config.DEBUG)

    # ── Create Required Directories ───────────────────────────────────
    Config.init_directories()

    # ── Configure Logging ─────────────────────────────────────────────
    _setup_logging(app)

    # ── Initialize Database ───────────────────────────────────────────
    from database.db import init_db
    init_db()
    app.logger.info("Database initialized.")

    # ── Register Blueprints ───────────────────────────────────────────
    _register_blueprints(app)

    # ── Register Error Handlers ───────────────────────────────────────
    _register_error_handlers(app)

    # ── Template Context Processors ───────────────────────────────────
    @app.context_processor
    def inject_globals():
        """Inject global variables into all templates."""
        return {
            "currency_symbol": Config.CURRENCY_SYMBOL,
            "app_name": "ProductIntel",
        }

    app.logger.info("Application initialized successfully.")
    return app


def _setup_logging(app: Flask) -> None:
    """Configure application and library logging."""
    log_format = Config.LOG_FORMAT
    log_level = getattr(logging, Config.LOG_LEVEL, logging.INFO)

    # File handler
    log_file = Config.LOGS_DIR / Config.LOG_FILE
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setLevel(log_level)
    file_handler.setFormatter(logging.Formatter(log_format))

    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    console_handler.setFormatter(logging.Formatter(log_format))

    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

    # Suppress noisy library loggers
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("matplotlib").setLevel(logging.WARNING)


def _register_blueprints(app: Flask) -> None:
    """Register all route blueprints."""
    from routes.home import home_bp
    from routes.products import products_bp
    from routes.search import search_bp
    from routes.analytics_routes import analytics_bp
    from routes.scraper_routes import scraper_bp
    from routes.export import export_bp

    app.register_blueprint(home_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(search_bp)
    app.register_blueprint(analytics_bp)
    app.register_blueprint(scraper_bp)
    app.register_blueprint(export_bp)

    app.logger.info("All blueprints registered.")


def _register_error_handlers(app: Flask) -> None:
    """Register custom error pages."""

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def internal_error(e):
        return render_template("500.html"), 500


# ═══════════════════════════════════════════════════════════════════════════
# APPLICATION ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════════

app = create_app()

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=Config.DEBUG,
        use_reloader=False,
    )
