"""
Interactive Jupyter notebook for Amazon Fraud Detection analysis.

This notebook demonstrates how to use the modular project structure
to run various analyses on Amazon review data.
"""
# Cell 1: Setup
import sys
sys.path.insert(0, '..')

from src.spark_utils import SparkSessionManager
from src.data import DataLoader, DataCleaner
from src.analysis import (
    TimelineAnalyzer, ProductAnalyzer, TextAnalyzer,
    ReviewerAnalyzer, DuplicateDetector, TemporalComparator
)
from src.visualization import Visualizer

# Initialize Spark
spark = SparkSessionManager.get_or_create_session()
SparkSessionManager.print_version()

# Cell 2: Load and Clean Data
loader = DataLoader(spark)
df_reviews, df_metadata = loader.load_all()

clean_df = DataCleaner.clean_reviews(df_reviews)
meta_clean = DataCleaner.clean_metadata(df_metadata)
df_joined = DataCleaner.join_data(clean_df, meta_clean)

# Cell 3: Timeline Analysis
timeline_analyzer = TimelineAnalyzer(clean_df)
yearly_df = timeline_analyzer.analyze_yearly_growth()
timeline_analyzer.get_top_monthly_spikes()

# Visualize
visualizer = Visualizer()
visualizer.plot_timeline_growth(yearly_df)

# Cell 4: Product Analysis
product_analyzer = ProductAnalyzer(clean_df, df_joined)
product_analyzer.get_top_products(10)
product_analyzer.get_top_categories(10)

# Cell 5: Text Sentiment Analysis
text_analyzer = TextAnalyzer(clean_df)
text_analyzer.compare_sentiment_words()

# Cell 6: Reviewer Analysis
reviewer_analyzer = ReviewerAnalyzer(df_joined)
reviewer_analyzer.analyze_reviewer_diversity()

# Cell 7: Duplicate Detection
detector = DuplicateDetector(df_joined)
dupes_df, metrics = detector.analyze_single_category()

# Cell 8: Temporal Comparison
comparator = TemporalComparator(df_joined)
comparison_df = comparator.compare_duplication_rates()
visualizer.plot_duplication_comparison(comparison_df)
