"""Production WSGI entry point; does not load demo data."""
from app import create_app
from config import ProductionConfig

app = create_app(ProductionConfig)
