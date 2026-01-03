"""
Temporal comparison analyzer for detecting evolution of fraud patterns.

Compares metrics between different time periods to identify changes in
fraud characteristics over time.
"""

from pyspark.sql import DataFrame
from pyspark.sql.functions import col
import pandas as pd
from src.config import ANALYSIS_CONFIG, TIME_PERIODS
from src.analysis.duplicate_detector import DuplicateDetector


class TemporalComparator:
    """
    Compares fraud detection metrics across different time periods.
    
    Analyzes how duplication patterns have evolved over time,
    particularly looking at pre-2022 vs. post-2022 data.
    """
    
    def __init__(self, df_joined: DataFrame):
        """
        Initialize TemporalComparator.
        
        Args:
            df_joined: Joined DataFrame with reviews and metadata
        """
        self.df_joined = df_joined
        self.detector = DuplicateDetector(df_joined)
        self.time_periods = TIME_PERIODS
    
    def split_by_time_period(
        self, target_category: str = None
    ) -> tuple:
        """
        Split data into recent and old periods.
        
        Args:
            target_category: Category to analyze (default: from config)
            
        Returns:
            tuple: (df_recent, df_old) filtered by time period
        """
        if target_category is None:
            target_category = ANALYSIS_CONFIG["lsh"]["target_category"]
        
        recent_year = self.time_periods["recent"]
        
        df_base = self.df_joined.filter(
            col("main_category") == target_category
        ).filter(col("review_text").isNotNull())
        
        df_recent = df_base.filter(col("review_year") >= recent_year)
        df_old = df_base.filter(col("review_year") < recent_year)
        
        print(f"\nTime Period Split:")
        print(f"  Recent (>= {recent_year}): {df_recent.count()} reviews")
        print(f"  Old (< {recent_year}): {df_old.count()} reviews")
        
        return df_recent, df_old
    
    def compare_duplication_rates(
        self, target_category: str = None
    ) -> pd.DataFrame:
        """
        Compare duplication rates between time periods.
        
        Args:
            target_category: Category to analyze (default: from config)
            
        Returns:
            pd.DataFrame: Comparison results
        """
        print(f"\n{'='*70}")
        print(f"TEMPORAL COMPARISON: Pre vs. Post {self.time_periods['recent']}")
        print(f"{'='*70}")
        
        # Split data by time period
        df_recent, df_old = self.split_by_time_period(target_category)
        
        # Create temporary DataFrames with combined vocabulary
        df_combined = df_recent.union(df_old)
        
        print(f"\nAnalyzing recent period ({self.time_periods['recent']}+)...")
        # Update the detector's df_joined temporarily
        self.detector.df_joined = df_recent
        dupes_recent, metrics_recent = self.detector.analyze_single_category(
            target_category
        )
        
        print(f"\nAnalyzing old period (< {self.time_periods['recent']})...")
        self.detector.df_joined = df_old
        dupes_old, metrics_old = self.detector.analyze_single_category(
            target_category
        )
        
        # Restore original DataFrame
        self.detector.df_joined = self.df_joined
        
        # Create comparison DataFrame
        comparison_df = pd.DataFrame({
            'Period': [f'Old (< {self.time_periods["recent"]})',
                      f'Recent ({self.time_periods["recent"]}+)'],
            'Total_Reviews': [metrics_old.get('total_reviews', 0),
                             metrics_recent.get('total_reviews', 0)],
            'Duplicate_Pairs': [metrics_old.get('duplicate_pairs', 0),
                               metrics_recent.get('duplicate_pairs', 0)],
            'Duplication_Rate_%': [metrics_old.get('duplication_rate', 0),
                                   metrics_recent.get('duplication_rate', 0)],
        })
        
        print(f"\n{'='*70}")
        print("COMPARISON RESULTS")
        print(f"{'='*70}")
        print(comparison_df.to_string(index=False))
        
        return comparison_df
