"""
Timeline analysis module for temporal trend analysis.

Analyzes review volume over time to identify growth patterns, seasonality,
and anomalies.
"""

import pandas as pd
from pyspark.sql import DataFrame
from pyspark.sql.functions import col
from src.config import ANALYSIS_CONFIG


class TimelineAnalyzer:
    """
    Analyzes review volume trends over time.
    
    Provides insights into:
    - Yearly growth rates
    - Monthly volume spikes
    - Seasonality patterns
    """
    
    def __init__(self, clean_df: DataFrame):
        """
        Initialize TimelineAnalyzer.
        
        Args:
            clean_df: Cleaned review DataFrame with temporal columns
        """
        self.clean_df = clean_df
        self._pdf_timeline = None
    
    def get_timeline_data(self) -> pd.DataFrame:
        """
        Generate timeline data aggregated by year and month.
        
        Returns:
            pd.DataFrame: Timeline data with review counts by year/month
        """
        if self._pdf_timeline is None:
            print("Aggregating timeline data...")
            timeline_config = ANALYSIS_CONFIG["timeline"]
            timeline_df = self.clean_df.groupBy(
                timeline_config["group_by"]
            ).count().orderBy(timeline_config["group_by"])
            self._pdf_timeline = timeline_df.toPandas()
        
        return self._pdf_timeline
    
    def analyze_yearly_growth(self) -> pd.DataFrame:
        """
        Analyze yearly review volume and year-over-year growth rates.
        
        Returns:
            pd.DataFrame: Yearly statistics with growth rates
        """
        pdf_timeline = self.get_timeline_data()
        
        print("\n=== 1. Yearly Total Review Volume ===")
        yearly_stats = pdf_timeline.groupby('review_year')['count'].sum().sort_index()
        yearly_growth = yearly_stats.pct_change() * 100
        
        yearly_df = pd.DataFrame({
            'Total_Reviews': yearly_stats,
            'YoY_Growth_(%)': yearly_growth
        })
        
        print(yearly_df)
        return yearly_df
    
    def get_top_monthly_spikes(self, top_n: int = 10) -> pd.DataFrame:
        """
        Get the top monthly spikes by volume.
        
        Args:
            top_n: Number of top spikes to return (default: 10)
            
        Returns:
            pd.DataFrame: Top N months with highest review volumes
        """
        pdf_timeline = self.get_timeline_data()
        
        print(f"\n=== 2. Top {top_n} Largest Monthly Spikes (by Volume) ===")
        top_months = pdf_timeline.sort_values(
            by='count', ascending=False
        ).head(top_n)
        print(top_months[['review_year', 'review_month', 'count']])
        
        return top_months
    
    def get_growth_spikes(self, top_n: int = 5, min_volume: int = 1000) -> pd.DataFrame:
        """
        Identify sudden growth spikes month-over-month.
        
        Args:
            top_n: Number of top spikes to return (default: 5)
            min_volume: Minimum review count to consider (default: 1000)
            
        Returns:
            pd.DataFrame: Months with highest growth rates
        """
        pdf_timeline = self.get_timeline_data()
        
        print(f"\n=== 3. Top {top_n} Sudden Jumps (by Growth Rate) ===")
        pdf_timeline['mom_growth'] = pdf_timeline['count'].pct_change() * 100
        meaningful_spikes = pdf_timeline[
            pdf_timeline['count'] > min_volume
        ].sort_values(by='mom_growth', ascending=False).head(top_n)
        
        print(meaningful_spikes[['review_year', 'review_month', 'count', 'mom_growth']])
        
        return meaningful_spikes
    
    def print_detailed_timeline(self, rows: int = 100):
        """
        Print detailed monthly timeline data.
        
        Args:
            rows: Number of rows to display (default: 100)
        """
        pdf_timeline = self.get_timeline_data()
        
        print(f"\n=== 4. Detailed Monthly View (First {rows} Rows) ===")
        pd.set_option('display.max_rows', rows)
        pd.set_option('display.min_rows', rows)
        print(pdf_timeline.head(rows))
        pd.reset_option('display.max_rows')
