"""
Database migration initialization script
Run this to initialize Flask-Migrate
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app import create_app, db
from flask_migrate import Migrate, init, migrate as create_migration, upgrade

# Create app
app = create_app('development')

# Initialize migrate
migrate_obj = Migrate(app, db)

if __name__ == '__main__':
    with app.app_context():
        # Initialize migrations directory
        print("Initializing migrations...")
        try:
            init()
            print("✅ Migrations directory created")
        except Exception as e:
            print(f"⚠️  Migrations may already exist: {e}")
        
        # Create initial migration
        print("\nCreating initial migration...")
        try:
            create_migration(message='Initial migration')
            print("✅ Initial migration created")
        except Exception as e:
            print(f"❌ Error creating migration: {e}")
        
        # Apply migration
        print("\nApplying migrations...")
        try:
            upgrade()
            print("✅ Migrations applied successfully")
        except Exception as e:
            print(f"❌ Error applying migrations: {e}")
