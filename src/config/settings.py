"""
Configuration settings for Amazon Fraud Detection project.

This module centralizes all configuration parameters including:
- Data paths (Google Cloud Storage)
- Spark settings
- Analysis parameters
- Visualization settings
"""

# ============================================================================
# SPARK CONFIGURATION
# ============================================================================
SPARK_APP_NAME = "Amazon_Fraud_Detection"
SPARK_MASTER = "local[*]"  # Change to appropriate cluster URL in production

# ============================================================================
# DATA PATHS - Google Cloud Storage
# ============================================================================
DATA_CONFIG = {
    "reviews_path": "gs://msca-bdp-data-open/final_project_reviews/reviews_parquet",
    "metadata_path": "gs://msca-bdp-data-open/final_project_reviews/meta_parquet",
}

# ============================================================================
# DATA CLEANING PARAMETERS
# ============================================================================
CLEANING_CONFIG = {
    "min_review_text_length": 0,  # Minimum characters in review text
    "remove_null_reviews": True,  # Filter out NULL review texts
}

# ============================================================================
# ANALYSIS PARAMETERS
# ============================================================================
ANALYSIS_CONFIG = {
    # Timeline Analysis
    "timeline": {
        "group_by": ["review_year", "review_month"],
    },
    
    # Top Products
    "top_products": {
        "limit": 10,
    },
    
    # Category Analysis
    "categories": {
        "limit": 10,
    },
    
    # Product Statistics
    "product_stats": {
        "rating_threshold": 4.9,
    },
    
    # Text Analysis
    "text_analysis": {
        "min_word_length": 3,
        "top_words_limit": 10,
        "rating_5_star": 5.0,
        "rating_1_star": 1.0,
    },
    
    # Reviewer Analysis
    "reviewer_analysis": {
        "top_reviewers_limit": 5,
    },
    
    # LSH (Duplicate Detection)
    "lsh": {
        "target_category": "Cell Phones & Accessories",
        "sample_rate": 0.02,
        "min_words_per_review": 3,
        "ngram_size": 3,
        "vocab_size": 10000,
        "min_doc_freq": 1.0,
        "num_hash_tables": 5,
        "similarity_threshold": 0.3,
        "seed": 42,
    },
}

# ============================================================================
# VISUALIZATION PARAMETERS
# ============================================================================
VISUALIZATION_CONFIG = {
    "figure_size": (10, 5),
    "figure_dpi": 100,
    "colors": {
        "primary": "#1f77b4",
        "secondary": "#ff7f0e",
        "success": "#2ca02c",
    },
    "plots": {
        "hist_bins": 20,
        "style": "seaborn-v0_8-darkgrid",
    },
}

# ============================================================================
# TIME PERIOD DEFINITIONS
# ============================================================================
TIME_PERIODS = {
    "recent": 2022,  # Recent data starts from this year (inclusive)
    "pre_2000_threshold": 2000,  # Data before this year is sparse
}

# ============================================================================
# CACHING AND PERFORMANCE
# ============================================================================
PERFORMANCE_CONFIG = {
    "enable_caching": True,
    "sampling_rates": {
        "lsh_analysis": 0.02,
        "correlation_analysis": 0.1,
    },
}
