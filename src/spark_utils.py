"""
Spark session management and initialization utilities.

This module provides utilities for creating and managing Spark sessions
with proper configuration and logging.
"""

from pyspark.sql import SparkSession
from src.config import SPARK_APP_NAME


class SparkSessionManager:
    """
    Manages the Spark session lifecycle.
    
    This class provides a singleton-like interface for creating and accessing
    a Spark session with pre-configured settings.
    """
    
    _session = None
    
    @classmethod
    def get_or_create_session(cls) -> SparkSession:
        """
        Get the existing Spark session or create a new one.
        
        Returns:
            SparkSession: The Spark session instance
        """
        if cls._session is None:
            print("Creating a new Spark Session...")
            cls._session = SparkSession.builder \
                .appName(SPARK_APP_NAME) \
                .getOrCreate()
        else:
            print("Spark Session already exists. Using the existing one.")
        
        return cls._session
    
    @classmethod
    def print_version(cls):
        """Print the Spark version being used."""
        session = cls.get_or_create_session()
        print(f"Spark Version: {session.version}")
    
    @classmethod
    def stop_session(cls):
        """Stop the Spark session."""
        if cls._session is not None:
            print("Stopping Spark Session...")
            cls._session.stop()
            cls._session = None
