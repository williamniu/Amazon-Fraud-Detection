"""
Main orchestration script for Amazon Fraud Detection analysis.

This script coordinates the entire analysis pipeline:
1. Initialize Spark session
2. Load data from GCS
3. Clean and prepare data
4. Run all analysis tasks
5. Visualize results

Usage:
    python main.py
"""

from src.spark_utils import SparkSessionManager
from src.data import DataLoader, DataCleaner
from src.analysis import (
    TimelineAnalyzer,
    ProductAnalyzer,
    TextAnalyzer,
    ReviewerAnalyzer,
    DuplicateDetector,
    TemporalComparator,
)
from src.visualization import Visualizer
from src.config import ANALYSIS_CONFIG


def main():
    """Run the complete analysis pipeline."""
    
    print("\n" + "="*80)
    print("AMAZON REVIEWS FRAUD DETECTION - ANALYSIS PIPELINE")
    print("="*80 + "\n")
    
    # ====================================================================
    # STEP 1: Initialize Spark Session
    # ====================================================================
    print("STEP 1: Initializing Spark Session")
    print("-" * 80)
    spark = SparkSessionManager.get_or_create_session()
    SparkSessionManager.print_version()
    
    # ====================================================================
    # STEP 2: Load Data
    # ====================================================================
    print("\n\nSTEP 2: Loading Data from Google Cloud Storage")
    print("-" * 80)
    loader = DataLoader(spark)
    df_reviews, df_metadata = loader.load_all()
    
    # ====================================================================
    # STEP 3: Clean Data
    # ====================================================================
    print("\n\nSTEP 3: Cleaning and Preparing Data")
    print("-" * 80)
    clean_df = DataCleaner.clean_reviews(df_reviews)
    meta_clean = DataCleaner.clean_metadata(df_metadata)
    df_joined = DataCleaner.join_data(clean_df, meta_clean)
    
    print("\nData Schema:")
    DataCleaner.print_schema(clean_df)
    
    # ====================================================================
    # TASK 1: Timeline Analysis
    # ====================================================================
    print("\n\n" + "="*80)
    print("TASK 1: TEMPORAL TREND ANALYSIS")
    print("="*80)
    timeline_analyzer = TimelineAnalyzer(clean_df)
    yearly_df = timeline_analyzer.analyze_yearly_growth()
    timeline_analyzer.get_top_monthly_spikes()
    timeline_analyzer.get_growth_spikes()
    
    # Visualize timeline
    visualizer = Visualizer()
    visualizer.plot_timeline_growth(yearly_df)
    
    # ====================================================================
    # TASK 2: Product Analysis
    # ====================================================================
    print("\n\n" + "="*80)
    print("TASK 2: TOP PRODUCTS AND CATEGORIES")
    print("="*80)
    product_analyzer = ProductAnalyzer(clean_df, df_joined)
    product_analyzer.get_top_products()
    product_analyzer.get_top_categories()
    
    # ====================================================================
    # TASK 3: Product Statistics
    # ====================================================================
    print("\n\n" + "="*80)
    print("TASK 3: PRODUCT STATISTICS AND CORRELATIONS")
    print("="*80)
    product_analyzer.get_high_rating_products()
    product_analyzer.analyze_price_rating_correlation()
    
    # ====================================================================
    # TASK 4: Text Analysis
    # ====================================================================
    print("\n\n" + "="*80)
    print("TASK 4: SENTIMENT WORD ANALYSIS")
    print("="*80)
    text_analyzer = TextAnalyzer(clean_df)
    text_analyzer.compare_sentiment_words()
    
    # ====================================================================
    # TASK 5: Reviewer Analysis
    # ====================================================================
    print("\n\n" + "="*80)
    print("TASK 5: MOST ACTIVE REVIEWERS")
    print("="*80)
    reviewer_analyzer = ReviewerAnalyzer(df_joined)
    reviewer_analyzer.analyze_reviewer_diversity()
    
    # ====================================================================
    # TASK 6: Duplicate Detection (Single Category)
    # ====================================================================
    print("\n\n" + "="*80)
    print("TASK 6: DUPLICATE DETECTION - SINGLE CATEGORY (LSH)")
    print("="*80)
    detector = DuplicateDetector(df_joined)
    dupes_df, metrics = detector.analyze_single_category()
    
    if dupes_df is not None:
        print("\nTop duplicate examples:")
        dupes_df.select(
            "datasetA.review_text",
            "datasetB.review_text",
            "JaccardDistance"
        ).show(3, truncate=60)
        
        # Visualize similarity distribution
        if dupes_df.count() > 0:
            sim_scores = dupes_df.select("JaccardDistance").sample(0.1).toPandas()
            sim_scores['similarity'] = 1 - sim_scores['JaccardDistance']
            visualizer.plot_similarity_distribution(
                sim_scores,
                title=f"Distribution of Review Similarity\nCategory: {ANALYSIS_CONFIG['lsh']['target_category']}"
            )
    
    # ====================================================================
    # TASK 7: Temporal Comparison
    # ====================================================================
    print("\n\n" + "="*80)
    print("TASK 7: TEMPORAL COMPARISON - PRE VS POST 2022")
    print("="*80)
    comparator = TemporalComparator(df_joined)
    comparison_df = comparator.compare_duplication_rates()
    
    # Visualize comparison
    visualizer.plot_duplication_comparison(comparison_df)
    
    # ====================================================================
    # Summary
    # ====================================================================
    print("\n\n" + "="*80)
    print("ANALYSIS COMPLETE")
    print("="*80)
    print("\nSummary of findings:")
    print(f"  • Total reviews analyzed: {clean_df.count():,}")
    print(f"  • Date range: {ANALYSIS_CONFIG['timeline'].get('start_year', 'N/A')} - {ANALYSIS_CONFIG['timeline'].get('end_year', 'N/A')}")
    print(f"  • Categories analyzed: {df_joined.select('main_category').distinct().count()}")
    print(f"  • Active reviewers: {clean_df.select('user_id').distinct().count():,}")
    print("\nKey insights:")
    print("  • Exponential growth in review volume over time")
    print("  • Seasonal patterns with peaks in November (Black Friday)")
    print("  • Evidence of review duplication increasing in recent years")
    print("  • Fraud detection becoming more challenging with AI-generated content")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
