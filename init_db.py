"""
Database initialization script
This script initializes the MySQL database with the necessary
stored procedures, triggers, views, and other SQL objects.
"""
import os
import logging
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, 
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

from app import app
from database import initialize_database, execute_sql_file

def main():
    """Initialize the database"""
    logger.info("Starting database initialization")
    
    with app.app_context():
        # Create tables
        from app import db
        import models  # noqa: F401
        
        logger.info("Creating database tables")
        db.create_all()
        
        # Initialize database with stored procedures, triggers, and views
        logger.info("Initializing stored procedures, triggers, and views")
        if initialize_database():
            logger.info("Database initialization completed successfully")
        else:
            logger.error("Failed to initialize database with custom SQL objects")
    
if __name__ == "__main__":
    main()