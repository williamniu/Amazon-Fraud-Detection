# Amazon Reviews Fraud Detection

A comprehensive big data analysis project for detecting fraudulent reviews and understanding fraud patterns in Amazon product reviews using Apache Spark and machine learning techniques.

## 📋 Project Overview

This project analyzes millions of Amazon reviews to:
- Identify suspicious review patterns and duplicates
- Detect temporal trends and anomalies
- Analyze reviewer behavior
- Quantify the evolution of fraud techniques over time
- Understand how AI-generated content is changing fraud detection effectiveness

**Key Finding**: Duplication-based fraud detection has become **significantly less effective** in recent years (post-2022) due to the adoption of generative AI tools that create unique variations of fraudulent content.

## 🏗️ Project Architecture

```
amazon-fraud-detection/
├── src/                          # Source code modules
│   ├── __init__.py
│   ├── config/                   # Configuration management
│   │   ├── __init__.py
│   │   └── settings.py          # Centralized settings
│   ├── data/                     # Data loading and cleaning
│   │   ├── __init__.py
│   │   ├── data_loader.py       # GCS data ingestion
│   │   └── data_cleaning.py     # Data preprocessing
│   ├── analysis/                 # Statistical & ML analysis
│   │   ├── __init__.py
│   │   ├── timeline_analyzer.py          # Temporal trend analysis
│   │   ├── product_analyzer.py           # Product & category analysis
│   │   ├── text_analyzer.py              # Sentiment word analysis
│   │   ├── reviewer_analyzer.py          # Reviewer behavior analysis
│   │   ├── duplicate_detector.py         # LSH-based duplicate detection
│   │   └── temporal_comparator.py        # Pre/post comparison
│   ├── visualization/            # Visualization utilities
│   │   └── __init__.py
│   └── spark_utils.py            # Spark session management
├── notebooks/                     # Jupyter notebooks
│   └── analysis_notebook.py       # Interactive analysis example
├── docs/                          # Documentation
├── main.py                        # Pipeline orchestration
├── requirements.txt               # Python dependencies
├── .gitignore                     # Git ignore rules
└── README.md                      # This file
```

## 🔑 Key Features

### 1. **Modular Architecture**
   - Clean separation of concerns
   - Reusable components for different analyses
   - Easy to extend and maintain

### 2. **Data Pipeline**
   - Efficient reading from Google Cloud Storage (GCS)
   - Automatic schema inference and type conversion
   - Data quality validation and cleaning

### 3. **Analysis Modules**

   **Timeline Analysis**: 
   - Yearly growth rates with YoY changes
   - Identification of monthly spikes
   - Seasonality patterns (Black Friday, Prime Day)

   **Product Analysis**:
   - Top 10 products by review volume
   - Category distribution analysis
   - Price vs. Rating correlations

   **Text Analysis**:
   - Word frequency in 5-star vs 1-star reviews
   - Sentiment pattern identification
   - N-gram based feature extraction

   **Reviewer Analysis**:
   - Identification of most active reviewers
   - Category diversity metrics
   - Potential fraud indicator detection

   **Duplicate Detection**:
   - MinHash LSH algorithm for efficiency
   - N-gram based text vectorization
   - Jaccard similarity matching
   - Category-specific analysis

   **Temporal Comparison**:
   - Pre-2022 vs Post-2022 fraud metrics
   - Evolution of duplication strategies
   - AI-generated content detection challenges

### 4. **Visualization**
   - Timeline growth charts
   - Similarity distribution histograms
   - Comparative analysis plots
   - Interactive Jupyter notebook support

## 📊 Analysis Tasks

| Task | Description | Key Metric |
|------|-------------|-----------|
| 1 | **Timeline Analysis** | YoY growth rates, seasonal patterns |
| 2 | **Top Products** | Most reviewed products (top 10) |
| 3 | **Categories** | Review distribution by category |
| 4 | **Product Stats** | Ratings, prices, correlations |
| 5 | **Sentiment Words** | Common words in 5-star vs 1-star |
| 6 | **Active Reviewers** | Top reviewers and their diversity |
| 7 | **Duplicate Detection** | Similar reviews using LSH (single category) |
| 8 | **Temporal Comparison** | Duplication rate evolution over time |

## 🚀 Quick Start

### Prerequisites
- Python 3.7+
- Apache Spark 3.0+
- Google Cloud credentials (for GCS access)
- PySpark, Pandas, Matplotlib installed

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/amazon-fraud-detection.git
cd amazon-fraud-detection

# Install dependencies
pip install -r requirements.txt
```

### Usage

**Run the full analysis pipeline:**
```bash
python main.py
```

**Use in Jupyter notebook:**
```python
from src.spark_utils import SparkSessionManager
from src.data import DataLoader, DataCleaner
from src.analysis import TimelineAnalyzer

# Initialize
spark = SparkSessionManager.get_or_create_session()
loader = DataLoader(spark)
df_reviews, df_metadata = loader.load_all()

# Clean data
clean_df = DataCleaner.clean_reviews(df_reviews)

# Analyze
timeline = TimelineAnalyzer(clean_df)
yearly_stats = timeline.analyze_yearly_growth()
```

**Interactive Jupyter notebook:**
```bash
jupyter notebook notebooks/analysis_notebook.py
```

## 📈 Key Findings

### 1. **Exponential Growth**
- Dataset spans 1998-2018 with exponential growth
- 2013 marked a major inflection point (180% YoY growth)
- Shifted from early adoption to mass-market dominance

### 2. **Seasonality Patterns**
- Consistent spikes in November (Black Friday)
- Secondary spikes in July (Amazon Prime Day)
- Q1 valleys reflecting post-holiday drops

### 3. **Fraud Evolution**
- **Pre-2022**: High duplication rates with copy-pasted reviews
- **Post-2022**: Lower duplication rates due to AI-generated variations
- **Implication**: Traditional duplicate detection becoming ineffective

### 4. **Reviewer Behavior**
- Top reviewers are "power users" with 3,000+ reviews each
- Top 5 reviewers cover 10-21 distinct product categories
- Indicates both trusted and potential fraudulent reviewers

### 5. **Sentiment Analysis**
- **5-star reviews**: Dominated by emotional words ("Great", "Love", "Good")
- **1-star reviews**: Focused on product descriptors ("Product", "Phone", "They")
- Suggests different writing patterns between genuine and fake reviews

## 🔧 Configuration

All configuration is centralized in `src/config/settings.py`:

```python
# Data paths (GCS)
DATA_CONFIG = {
    "reviews_path": "gs://...",
    "metadata_path": "gs://...",
}

# Analysis parameters
ANALYSIS_CONFIG = {
    "lsh": {
        "target_category": "Cell Phones & Accessories",
        "sample_rate": 0.02,
        "similarity_threshold": 0.3,
        ...
    }
}

# Visualization settings
VISUALIZATION_CONFIG = {
    "figure_size": (10, 5),
    "colors": {...}
}
```

## 📚 Data Source

- **Reviews Dataset**: ~66 million records from Amazon reviews (1998-2018)
- **Metadata**: Product information including categories and prices
- **Source**: UChicago Big Data & Cloud Computing Course (GCS bucket)

### Data Schema

**Reviews Table**:
```
user_id           STRING    - User identifier
product_id        STRING    - Product ASIN
review_title      STRING    - Review headline
review_text       STRING    - Full review content
rating            FLOAT     - 1-5 star rating
verified_purchase BOOLEAN   - Purchase verification status
review_date       DATE      - Review timestamp (date)
review_year       INTEGER   - Year of review
review_month      INTEGER   - Month of review
```

**Metadata Table**:
```
meta_asin         STRING    - Product ASIN (join key)
main_category     STRING    - Product category
price             FLOAT     - Product price in USD
```

## 🛠️ Technology Stack

- **Distributed Computing**: Apache Spark 3.0+
- **ML Libraries**: Spark MLlib (LSH, NLP pipelines)
- **Data Processing**: PySpark SQL, DataFrame API
- **Visualization**: Matplotlib, Seaborn
- **Data Format**: Parquet (columnar storage)
- **Cloud Storage**: Google Cloud Storage (GCS)
- **Notebook**: Jupyter for interactive analysis

## 📖 Module Documentation

### `config/settings.py`
Centralized configuration for:
- Spark application settings
- Data paths (GCS)
- Analysis parameters (LSH, text analysis)
- Visualization preferences

### `data/data_loader.py`
```python
loader = DataLoader(spark)
reviews_df = loader.load_reviews()
metadata_df = loader.load_metadata()
```

### `data/data_cleaning.py`
```python
clean_df = DataCleaner.clean_reviews(df_raw)
meta_clean = DataCleaner.clean_metadata(df_meta)
df_joined = DataCleaner.join_data(clean_df, meta_clean)
```

### `analysis/timeline_analyzer.py`
```python
timeline = TimelineAnalyzer(clean_df)
yearly_df = timeline.analyze_yearly_growth()
top_spikes = timeline.get_top_monthly_spikes(top_n=10)
```

### `analysis/duplicate_detector.py`
```python
detector = DuplicateDetector(df_joined)
dupes, metrics = detector.analyze_single_category("Cell Phones & Accessories")
# Returns: duplicate_pairs DataFrame and metrics dict
```

### `visualization/__init__.py`
```python
viz = Visualizer()
viz.plot_timeline_growth(yearly_df)
viz.plot_duplication_comparison(comparison_df)
viz.plot_similarity_distribution(sim_scores)
```

## 🔍 Advanced Usage

### Custom Category Analysis
```python
from src.analysis.duplicate_detector import DuplicateDetector

detector = DuplicateDetector(df_joined)
dupes, metrics = detector.analyze_single_category(
    target_category="All Beauty"
)

print(f"Duplication Rate: {metrics['duplication_rate']:.2f}%")
```

### Time Period Comparison
```python
from src.analysis.temporal_comparator import TemporalComparator

comparator = TemporalComparator(df_joined)
comparison = comparator.compare_duplication_rates()
# Compares pre-2022 vs post-2022 fraud metrics
```

## 📊 Expected Output

Running `python main.py` generates:

1. **Console Output**:
   - Data loading status and counts
   - Data quality metrics
   - Analysis results (tables, statistics)
   - Key findings and insights

2. **Visualizations** (in Jupyter):
   - Timeline growth charts
   - Similarity score distributions
   - Comparative analysis plots

## ⚙️ Performance Considerations

- **Caching**: DataFrames are cached after expensive operations
- **Sampling**: LSH analysis uses 2% sampling for efficiency (configurable)
- **Partitioning**: Automatic partitioning for large-scale Spark operations
- **Memory**: Configured for local/cluster execution

## 🐛 Troubleshooting

**Issue: GCS credential errors**
```bash
# Set up Google Cloud authentication
gcloud auth application-default login
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/credentials.json
```

**Issue: Java/Spark not found**
```bash
# Ensure Spark environment variables
export SPARK_HOME=/path/to/spark
export PATH=$SPARK_HOME/bin:$PATH
```

**Issue: Out of memory**
```python
# Reduce sampling rate in config/settings.py
PERFORMANCE_CONFIG = {
    "sampling_rates": {
        "lsh_analysis": 0.01,  # Reduced from 0.02
    }
}
```

## 🤝 Contributing

Contributions welcome! Areas for enhancement:
- Additional fraud detection algorithms
- Real-time streaming analysis
- Advanced NLP techniques (BERT, transformers)
- Automated reporting and alerts

## 📝 License

MIT License - Feel free to use this project for education and research

## 👨‍💼 Author

**William Niu**
- University of Chicago
- Big Data & Cloud Computing (Fall 2025)
- Final Project

## 🔗 References

- [Apache Spark Documentation](https://spark.apache.org/docs/latest/)
- [PySpark MLlib](https://spark.apache.org/docs/latest/ml-guide.html)
- [Locality Sensitive Hashing](https://en.wikipedia.org/wiki/Locality-sensitive_hashing)
- [MinHash Algorithm](https://en.wikipedia.org/wiki/MinHash)

## 📞 Contact & Questions

For questions about this project, please open an issue on GitHub or contact the author.

---

**Last Updated**: January 2026
**Project Status**: Complete ✅
