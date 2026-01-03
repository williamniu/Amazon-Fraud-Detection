"""
Reviewer behavior analysis module.

Analyzes reviewer characteristics and activity patterns.
"""

from pyspark.sql import DataFrame
from pyspark.sql.functions import col, count as spark_count, countDistinct, desc
from src.config import ANALYSIS_CONFIG


class ReviewerAnalyzer:
    """
    Analyzes reviewer behavior and characteristics.
    
    Provides insights into:
    - Most active reviewers
    - Reviewer diversity (category coverage)
    - Review patterns
    """
    
    def __init__(self, df_joined: DataFrame):
        """
        Initialize ReviewerAnalyzer.
        
        Args:
            df_joined: Joined DataFrame with reviews and metadata
        """
        self.df_joined = df_joined
    
    def get_top_reviewers(self, limit: int = None) -> DataFrame:
        """
        Identify the most active reviewers by review count.
        
        Args:
            limit: Number of top reviewers (default: from config)
            
        Returns:
            DataFrame: Top reviewers with activity metrics
        """
        if limit is None:
            limit = ANALYSIS_CONFIG["reviewer_analysis"]["top_reviewers_limit"]
        
        print(f"\n=== Top {limit} Most Active Reviewers ===")
        reviewer_stats = self.df_joined.groupBy("user_id").agg(
            spark_count("*").alias("total_reviews"),
            countDistinct("main_category").alias("unique_categories")
        ).orderBy(col("total_reviews").desc()).limit(limit)
        
        reviewer_stats.show()
        return reviewer_stats
    
    def analyze_reviewer_diversity(self):
        """
        Analyze the diversity of categories reviewed by top reviewers.
        """
        print("\n" + "="*70)
        print("REVIEWER DIVERSITY ANALYSIS")
        print("="*70)
        
        top_reviewers = self.get_top_reviewers()
        
        print("\nKey Insights:")
        print("- Top reviewers typically review across multiple categories")
        print("- This indicates power users who engage with diverse products")
        print("- Useful for identifying both trusted and potentially fraudulent reviewers")
        print("="*70)
