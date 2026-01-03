"""
Product and category analysis module.

Analyzes top products, categories, and their characteristics.
"""

import pandas as pd
from pyspark.sql import DataFrame
from pyspark.sql.functions import col, avg, count, desc, countDistinct
from src.config import ANALYSIS_CONFIG


class ProductAnalyzer:
    """
    Analyzes product-level metrics and characteristics.
    
    Provides insights into:
    - Top reviewed products
    - Product ratings and pricing
    - Category distribution
    """
    
    def __init__(self, clean_df: DataFrame, df_joined: DataFrame):
        """
        Initialize ProductAnalyzer.
        
        Args:
            clean_df: Cleaned review DataFrame (without metadata)
            df_joined: Joined DataFrame with reviews and metadata
        """
        self.clean_df = clean_df
        self.df_joined = df_joined
    
    def get_top_products(self, limit: int = None) -> DataFrame:
        """
        Get the most reviewed products.
        
        Args:
            limit: Number of top products (default: from config)
            
        Returns:
            DataFrame: Top N products with review counts
        """
        if limit is None:
            limit = ANALYSIS_CONFIG["top_products"]["limit"]
        
        print(f"\n=== Top {limit} Products by Review Count ===")
        top_products = self.clean_df.groupBy(
            "product_id"
        ).count().orderBy(
            col("count").desc()
        ).limit(limit)
        
        top_products.show()
        return top_products
    
    def get_top_categories(self, limit: int = None) -> DataFrame:
        """
        Get top categories by review volume.
        
        Args:
            limit: Number of top categories (default: from config)
            
        Returns:
            DataFrame: Top N categories with review counts
        """
        if limit is None:
            limit = ANALYSIS_CONFIG["categories"]["limit"]
        
        print(f"\n=== Review Volume by Category (Top {limit}) ===")
        cat_counts = self.df_joined.groupBy(
            "main_category"
        ).count().orderBy(
            col("count").desc()
        ).limit(limit)
        
        cat_counts.show(truncate=False)
        return cat_counts
    
    def analyze_product_stats(self) -> DataFrame:
        """
        Analyze product-level statistics: average rating, price, review count.
        
        Returns:
            DataFrame: Product statistics
        """
        print("\n=== Product Statistics Analysis ===")
        product_stats = self.df_joined.groupBy("product_id").agg(
            avg("rating").alias("avg_rating"),
            avg("price").alias("avg_price"),
            count("rating").alias("review_count")
        )
        
        return product_stats
    
    def get_high_rating_products(self, rating_threshold: float = None) -> DataFrame:
        """
        Get products with high average ratings.
        
        Args:
            rating_threshold: Minimum average rating (default: from config)
            
        Returns:
            DataFrame: Products with ratings >= threshold
        """
        if rating_threshold is None:
            rating_threshold = ANALYSIS_CONFIG["product_stats"]["rating_threshold"]
        
        product_stats = self.analyze_product_stats()
        
        print(f"Top reviewed products with > {rating_threshold} rating:")
        high_rating_products = product_stats.filter(
            col("avg_rating") >= rating_threshold
        ).orderBy(col("review_count").desc()).show(5)
        
        return high_rating_products
    
    def analyze_price_rating_correlation(self) -> float:
        """
        Analyze correlation between price and rating.
        
        Returns:
            float: Correlation coefficient
        """
        product_stats = self.analyze_product_stats()
        sample_rate = ANALYSIS_CONFIG["product_stats"].get("sample_rate", 0.1)
        
        stats_pdf = product_stats.select(
            "avg_rating", "avg_price", "review_count"
        ).sample(sample_rate).toPandas()
        
        correlation_matrix = stats_pdf.corr()
        print("\nCorrelation Matrix:")
        print(correlation_matrix)
        
        return correlation_matrix
