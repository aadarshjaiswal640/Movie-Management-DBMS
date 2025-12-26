"""
Database utilities
This module provides functions for working with the database, including:
- Executing SQL scripts from files
- Initializing the database with stored procedures, triggers, and views
"""
import os
import logging

from app import db
from sqlalchemy import text

# Configure logging
logger = logging.getLogger(__name__)

def execute_sql_file(file_path):
    """
    Execute SQL commands from a file
    """
    try:
        # Read the SQL file
        with open(file_path, 'r') as f:
            sql_content = f.read()
        
        # Split by delimiter to handle stored procedures and triggers
        # Default delimiter is semicolon
        commands = []
        current_command = ""
        delimiter = ";"
        in_delimiter_change = False
        lines = sql_content.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('--'):  # Skip empty lines and comments
                continue
                
            # Handle delimiter changes (common in stored procedures and triggers)
            if line.upper().startswith('DELIMITER'):
                if in_delimiter_change:
                    in_delimiter_change = False
                    delimiter = line.split()[1]
                else:
                    in_delimiter_change = True
                    if current_command:
                        commands.append(current_command)
                        current_command = ""
                    delimiter = ";"
                continue
            
            # Add line to current command
            current_command += line + "\n"
            
            # If line ends with delimiter, add command to list
            if line.endswith(delimiter):
                commands.append(current_command.strip())
                current_command = ""
        
        # Add any remaining command
        if current_command:
            commands.append(current_command)
        
        # Execute each command
        with db.engine.connect() as conn:
            for cmd in commands:
                if cmd.strip():  # Skip empty commands
                    try:
                        conn.execute(text(cmd))
                        conn.commit()
                        logger.debug(f"Executed SQL command: {cmd[:50]}...")
                    except Exception as e:
                        logger.error(f"Error executing SQL command: {cmd[:100]}...")
                        logger.error(f"Error details: {str(e)}")
                        conn.rollback()
                        # Don't raise, try to continue with other commands
        
        return True
    except Exception as e:
        logger.error(f"Error executing SQL file {file_path}: {str(e)}")
        return False

def initialize_database():
    """
    Initialize the database with required stored procedures, triggers and views
    """
    try:
        # Detect database type from connection URL
        db_url = str(db.engine.url)
        is_postgresql = 'postgresql' in db_url.lower()
        
        if is_postgresql:
            logger.info("PostgreSQL database detected, skipping MySQL-specific initializations")
            # For PostgreSQL, we'll handle operations directly in the application code
            # instead of using stored procedures
            return True
        else:
            # Path to MySQL setup file
            setup_file = os.path.join(os.path.dirname(__file__), 'mysql_scripts', 'setup.sql')
            
            # Execute setup SQL file for MySQL
            if os.path.exists(setup_file):
                logger.info(f"Executing MySQL setup file: {setup_file}")
                if execute_sql_file(setup_file):
                    logger.info("MySQL setup file executed successfully")
                    return True
                else:
                    logger.error("Failed to execute MySQL setup file")
                    return False
            else:
                logger.warning(f"MySQL setup file not found: {setup_file}")
                logger.info("Continuing without MySQL-specific initializations")
                return True
    except Exception as e:
        logger.error(f"Error initializing database: {str(e)}")
        return False