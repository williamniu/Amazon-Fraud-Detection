# Architecture Documentation

## Project Structure Overview

This document describes the architecture and design decisions for the Amazon Fraud Detection project.

## Design Principles

### 1. **Modularity**
- Each analysis task is encapsulated in its own class
- Clear separation between data loading, processing, and analysis
- Easy to test and reuse individual components

### 2. **Configuration-Driven**
- All settings centralized in `src/config/settings.py`
- Parameters easily adjustable without code changes
- Supports different environments (local, GCS, cloud)

### 3. **Scalability**
- Leverages Spark for distributed computing
- Supports sampling for large datasets
- Efficient algorithms (MinHash LSH for duplicate detection)

### 4. **Maintainability**
- Clear class hierarchies and inheritance
- Comprehensive docstrings
- Consistent naming conventions
- Type hints where applicable

## Module Hierarchy

```
src/
├── config/              # Configuration management
│   └── settings.py      # Centralized parameters
├── data/                # Data pipeline
│   ├── data_loader.py   # GCS data ingestion
│   └── data_cleaning.py # Data preprocessing & joins
├── analysis/            # Analysis modules
│   ├── timeline_analyzer.py       # Temporal trends
│   ├── product_analyzer.py        # Products & categories
│   ├── text_analyzer.py           # Text/sentiment analysis
│   ├── reviewer_analyzer.py       # Reviewer behavior
│   ├── duplicate_detector.py      # LSH-based detection
│   └── temporal_comparator.py     # Time-based comparison
├── visualization/       # Result visualization
│   └── __init__.py      # Visualizer class
└── spark_utils.py       # Spark session management
```

## Data Flow

```
Google Cloud Storage (GCS)
        ↓
DataLoader.load_reviews()
DataLoader.load_metadata()
        ↓
DataCleaner.clean_reviews()
DataCleaner.clean_metadata()
        ↓
DataCleaner.join_data()
        ↓
Analysis Modules:
├── TimelineAnalyzer
├── ProductAnalyzer
├── TextAnalyzer
├── ReviewerAnalyzer
├── DuplicateDetector
└── TemporalComparator
        ↓
Visualizer
        ↓
Results & Insights
```

## Key Classes

### 1. **SparkSessionManager** (`spark_utils.py`)
Manages Spark session lifecycle with singleton pattern.

```python
spark = SparkSessionManager.get_or_create_session()
SparkSessionManager.print_version()
SparkSessionManager.stop_session()
```

**Design Decision**: Singleton pattern prevents multiple Spark session creation.

### 2. **DataLoader** (`data/data_loader.py`)
Loads review and metadata from Google Cloud Storage.

```python
loader = DataLoader(spark)
reviews_df = loader.load_reviews()
metadata_df = loader.load_metadata()
```

**Design Decision**: Separate methods for each data source, clear error handling.

### 3. **DataCleaner** (`data/data_cleaning.py`)
Stateless utility class for data transformation and cleaning.

```python
clean_df = DataCleaner.clean_reviews(df_raw)
meta_clean = DataCleaner.clean_metadata(df_meta)
df_joined = DataCleaner.join_data(clean_df, meta_clean)
```

**Design Decision**: Static methods for transformations, can be chained easily.

### 4. **TimelineAnalyzer** (`analysis/timeline_analyzer.py`)
Analyzes temporal trends in review volume.

**Methods**:
- `analyze_yearly_growth()`: YoY growth analysis
- `get_top_monthly_spikes()`: Peak identification
- `get_growth_spikes()`: Sudden growth detection

**Design Decision**: Lazy evaluation of timeline data (cached after first access).

### 5. **DuplicateDetector** (`analysis/duplicate_detector.py`)
Identifies duplicate reviews using MinHash LSH.

**Key Algorithm**:
1. Text → Tokenization → N-grams
2. N-grams → Count Vectorization
3. Feature vectors → MinHash LSH
4. LSH → Similarity Join
5. Jaccard Distance < Threshold → Duplicates

**Design Decision**: Modular pipeline for easy algorithm substitution.

### 6. **TemporalComparator** (`analysis/temporal_comparator.py`)
Compares fraud metrics across time periods.

**Design Decision**: Uses DuplicateDetector internally, splits data by year.

### 7. **Visualizer** (`visualization/__init__.py`)
Creates publication-ready visualizations.

**Design Decision**: Abstracts matplotlib complexity, handles Jupyter display.

## Configuration System

### `src/config/settings.py`

Organized into logical sections:

1. **SPARK_APP_NAME**: Application identifier
2. **DATA_CONFIG**: GCS paths
3. **CLEANING_CONFIG**: Data quality parameters
4. **ANALYSIS_CONFIG**: Algorithm parameters
5. **VISUALIZATION_CONFIG**: Plot styling
6. **TIME_PERIODS**: Domain-specific constants
7. **PERFORMANCE_CONFIG**: Optimization settings

### Example: Modifying LSH Parameters

```python
# In src/config/settings.py
ANALYSIS_CONFIG = {
    "lsh": {
        "sample_rate": 0.02,           # Reduce for faster processing
        "similarity_threshold": 0.3,   # Adjust sensitivity
        "num_hash_tables": 5,          # Trade-off: accuracy vs speed
        ...
    }
}
```

## Analysis Workflow

### Timeline Analysis
```
Clean Reviews → Group by (Year, Month) → Count
              → Calculate YoY Growth
              → Identify Spikes
              → Visualize Trends
```

### Product Analysis
```
Clean Reviews → Group by Product → Count
             → Join with Metadata → Category + Price
             → Calculate Statistics
             → Correlation Analysis
```

### Text Analysis
```
Reviews → Split by Rating Level
        → Tokenize Text
        → Filter Short Words
        → Count Frequency
        → Compare 5-star vs 1-star
```

### Duplicate Detection
```
Reviews (Single Category) → Filter & Sample
                         → Tokenize
                         → N-grams
                         → Count Vectorize
                         → MinHash LSH
                         → Similarity Join
                         → Calculate Metrics
```

### Temporal Comparison
```
All Reviews (Category) → Split by Year (< 2022 vs >= 2022)
                      → Run Duplicate Detection (Both Periods)
                      → Compare Rates
                      → Visualize Evolution
```

## Performance Optimizations

### 1. **Caching**
```python
# Cache after expensive operations
df.cache()  # Persist in memory for reuse
```

### 2. **Sampling**
```python
# LSH analysis on sample
df_sample = df.sample(0.02, seed=42)
```

### 3. **Vectorization**
```python
# Avoid Python UDFs, use Spark SQL functions
# GOOD:
df.filter(col("rating") > 4.0)

# AVOID:
df.filter(lambda row: row.rating > 4.0)
```

### 4. **Partitioning**
```python
# Implicit by Spark's distributed architecture
# Explicit grouping by category for focused analysis
df.groupBy("main_category")
```

## Extension Points

### Adding New Analysis

1. Create new class in `src/analysis/`
2. Inherit common patterns
3. Update `src/analysis/__init__.py`
4. Call from `main.py`

Example:
```python
# src/analysis/rating_evolution.py
class RatingEvolutionAnalyzer:
    def __init__(self, clean_df):
        self.clean_df = clean_df
    
    def analyze_rating_trends(self):
        # Implementation
        pass
```

### Modifying Parameters

Edit `src/config/settings.py` without touching analysis code:

```python
# Increase LSH sensitivity
ANALYSIS_CONFIG["lsh"]["similarity_threshold"] = 0.2  # Was 0.3

# Change target category
ANALYSIS_CONFIG["lsh"]["target_category"] = "All Beauty"
```

### Custom Visualization

```python
# src/visualization/__init__.py
def plot_custom_metric(self, data, title):
    # Custom plotting logic
    pass
```

## Error Handling

### Data Loading
```python
try:
    df = spark.read.parquet(path)
except Exception as e:
    print(f"✗ Error loading data: {str(e)}")
    raise
```

### Vectorization Edge Cases
```python
# Filter empty vectors before LSH
check_non_zero = udf(lambda v: v.numNonzeros() > 0, BooleanType())
df_clean = df.filter(check_non_zero(col("features")))
```

## Testing Strategy

### Unit Testing (Recommended)
```python
import pytest
from src.analysis.product_analyzer import ProductAnalyzer

def test_top_products():
    mock_df = create_mock_reviews()
    analyzer = ProductAnalyzer(mock_df, mock_df)
    top_10 = analyzer.get_top_products(10)
    assert top_10.count() == 10
```

### Integration Testing
```python
# End-to-end pipeline test
def test_full_pipeline():
    spark = SparkSessionManager.get_or_create_session()
    loader = DataLoader(spark)
    df_reviews, df_meta = loader.load_all()
    # Verify data loaded correctly
```

## Deployment Considerations

### Local Development
```bash
python main.py  # Uses local Spark
```

### Distributed Execution
```bash
spark-submit \
  --master yarn \
  --deploy-mode cluster \
  --num-executors 10 \
  main.py
```

### Cloud Execution (Google Dataproc)
```bash
gcloud dataproc jobs submit pyspark \
  --cluster my-cluster \
  main.py
```

## Version Control & Git Workflow

```bash
# Feature branch
git checkout -b analysis/new-detector

# Commit modular changes
git add src/analysis/new_detector.py
git commit -m "feat: add novel fraud detection algorithm"

# Create pull request for review
git push origin analysis/new-detector
```

## Documentation Standards

Each module includes:
- Module docstring (purpose, scope)
- Class docstrings (responsibilities, attributes)
- Method docstrings (parameters, returns, raises)
- Inline comments for complex logic

Example:
```python
class MyAnalyzer:
    """
    Analyzes XYZ aspect of reviews.
    
    This class provides:
    - Feature A
    - Feature B
    
    Attributes:
        df: Input DataFrame
        config: Analysis parameters
    """
    
    def analyze_something(self, param: int) -> DataFrame:
        """
        Analyze something.
        
        Args:
            param: Configuration parameter
            
        Returns:
            DataFrame with analysis results
            
        Raises:
            ValueError: If param is invalid
        """
```

## Future Enhancements

1. **Real-time Streaming**: Kafka + Structured Streaming
2. **Advanced NLP**: Transformers (BERT) for semantic similarity
3. **Deep Learning**: Neural networks for fraud classification
4. **Automated Reporting**: Scheduled reports to stakeholders
5. **Monitoring**: Production metrics and alerting
6. **A/B Testing**: Algorithm comparison framework

---

**Last Updated**: January 2026
