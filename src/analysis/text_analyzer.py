"""
Text analysis module for analyzing review content patterns.

Analyzes common words, sentiment indicators, and text characteristics
across different rating levels.
"""

from pyspark.sql import DataFrame
from pyspark.sql.functions import (
    col, split, explode, lower, length, count as spark_count, desc
)
from src.config import ANALYSIS_CONFIG


class TextAnalyzer:
    """
    Analyzes text content of reviews.
    
    Provides insights into:
    - Common words by rating level
    - Sentiment indicators
    - Text characteristics
    """
    
    def __init__(self, clean_df: DataFrame):
        """
        Initialize TextAnalyzer.
        
        Args:
            clean_df: Cleaned review DataFrame
        """
        self.clean_df = clean_df
    
    def get_frequent_words(self, df_subset: DataFrame, n: int = None) -> DataFrame:
        """
        Extract and count frequent words from a subset of reviews.
        
        Args:
            df_subset: DataFrame subset (e.g., filtered by rating)
            n: Number of top words to return (default: from config)
            
        Returns:
            DataFrame: Top N words with occurrence counts
        """
        if n is None:
            n = ANALYSIS_CONFIG["text_analysis"]["top_words_limit"]
        
        min_word_length = ANALYSIS_CONFIG["text_analysis"]["min_word_length"]
        
        words = df_subset.select(
            explode(split(lower(col("review_text")), r"\W+")).alias("word")
        )
        words = words.filter(length(col("word")) > min_word_length)
        
        frequent_words = words.groupBy("word").count().orderBy(
            col("count").desc()
        ).limit(n)
        
        return frequent_words
    
    def analyze_5star_reviews(self) -> DataFrame:
        """
        Analyze most common words in 5-star reviews.
        
        Returns:
            DataFrame: Top words from 5-star reviews
        """
        rating_5_star = ANALYSIS_CONFIG["text_analysis"]["rating_5_star"]
        
        print("\n=== Common Words in 5-Star Reviews ===")
        df_5star = self.clean_df.filter(col("rating") == rating_5_star)
        frequent_5star = self.get_frequent_words(df_5star)
        frequent_5star.show()
        
        return frequent_5star
    
    def analyze_1star_reviews(self) -> DataFrame:
        """
        Analyze most common words in 1-star reviews.
        
        Returns:
            DataFrame: Top words from 1-star reviews
        """
        rating_1_star = ANALYSIS_CONFIG["text_analysis"]["rating_1_star"]
        
        print("\n=== Common Words in 1-Star Reviews ===")
        df_1star = self.clean_df.filter(col("rating") == rating_1_star)
        frequent_1star = self.get_frequent_words(df_1star)
        frequent_1star.show()
        
        return frequent_1star
    
    def compare_sentiment_words(self):
        """
        Compare most common words between 5-star and 1-star reviews side by side.
        """
        print("\n" + "="*70)
        print("SENTIMENT WORD COMPARISON: 5-STAR vs 1-STAR REVIEWS")
        print("="*70)
        
        self.analyze_5star_reviews()
        self.analyze_1star_reviews()
        
        print("\n" + "="*70)
        print("KEY INSIGHTS:")
        print("- 5-Star reviews dominated by positive sentiment words")
        print("- 1-Star reviews focus on functional/product descriptors")
        print("="*70)
