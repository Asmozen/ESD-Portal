"""
Flask Application Entry Point
WHY: Assembles all components into a runnable application
"""

from flask import Flask
import os
import sys

# Add project root to path
sys.path.append(os.path.dirname(__file__))

from routes.main import main_bp
from routes.ionizer_routes import ionizer_bp
from routes.report_routes import report_bp
from database.db_setup import init_database, seed_specification_limits


def create_app():
    """
    Application factory pattern
    WHY: Allows multiple instances for testing, makes configuration cleaner
    """
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = 'esd-portal-dev-key-change-in-production'
    app.config['JSON_SORT_KEYS'] = False  # Preserve JSON key order
    
    # Initialize database if it doesn't exist
    db_path = os.path.join(os.path.dirname(__file__), 'database', 'esd_data.db')
    if not os.path.exists(db_path):
        print("Database not found. Initializing...")
        init_database()
        seed_specification_limits()
        print("Database initialized successfully!")
    
    # Register blueprints
    app.register_blueprint(main_bp)
    app.register_blueprint(ionizer_bp)
    app.register_blueprint(report_bp)
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(e):
        return {"error": "Resource not found"}, 404
    
    @app.errorhandler(500)
    def internal_error(e):
        return {"error": "Internal server error"}, 500
    
    return app


if __name__ == '__main__':
    app = create_app()
    
    print("=" * 60)
    print("ESD Data Portal - Phase 1: Ionizer Performance Tracking")
    print("=" * 60)
    print("\nStarting Flask development server...")
    print("Access the portal at: http://localhost:5000")
    print("\nPress CTRL+C to stop the server")
    print("=" * 60)
    
    # Run development server
    # WHY debug=True: Auto-reloads on code changes, shows detailed errors
    # WHY host='0.0.0.0': Allows access from other devices on network
    app.run(debug=True, host='0.0.0.0', port=5000)