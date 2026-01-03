# Quick Reference Guide

## 🚀 Quick Start (5 minutes)

### 1. Setup
```bash
cd amazon-fraud-detection
python -m venv venv
source venv/bin/activate  # macOS/Linux
.\venv\Scripts\Activate.ps1  # Windows
pip install -r requirements.txt
```

### 2. Run Full Pipeline
```bash
python main.py
```

### 3. Use in Python Script
```python
from src.spark_utils import SparkSessionManager
from src.data import DataLoader, DataCleaner
from src.analysis import TimelineAnalyzer

spark = SparkSessionManager.get_or_create_session()
loader = DataLoader(spark)
df_reviews, df_metadata = loader.load_all()
clean_df = DataCleaner.clean_reviews(df_reviews)
timeline = TimelineAnalyzer(clean_df)
timeline.analyze_yearly_growth()
```

## 📚 Module Quick Reference

### `config/settings.py` - Change Parameters Here
```python
# All configurable in one place:
DATA_CONFIG          # GCS paths
CLEANING_CONFIG      # Data filtering
ANALYSIS_CONFIG      # Algorithm parameters
VISUALIZATION_CONFIG # Plot styling
```

### `data/data_loader.py` - Load Data
```python
loader = DataLoader(spark)
reviews = loader.load_reviews()      # From GCS
metadata = loader.load_metadata()    # From GCS
```

### `data/data_cleaning.py` - Clean Data
```python
clean_df = DataCleaner.clean_reviews(raw_df)
meta_clean = DataCleaner.clean_metadata(raw_meta)
df_joined = DataCleaner.join_data(clean_df, meta_clean)
```

### `analysis/timeline_analyzer.py` - Temporal Trends
```python
timeline = TimelineAnalyzer(clean_df)
yearly = timeline.analyze_yearly_growth()
spikes = timeline.get_top_monthly_spikes(10)
growth = timeline.get_growth_spikes(5)
```

### `analysis/product_analyzer.py` - Products & Categories
```python
product = ProductAnalyzer(clean_df, df_joined)
top10 = product.get_top_products(10)
categories = product.get_top_categories(10)
stats = product.analyze_product_stats()
```

### `analysis/text_analyzer.py` - Sentiment Words
```python
text = TextAnalyzer(clean_df)
five_star = text.analyze_5star_reviews()
one_star = text.analyze_1star_reviews()
text.compare_sentiment_words()
```

### `analysis/reviewer_analyzer.py` - Reviewer Behavior
```python
reviewer = ReviewerAnalyzer(df_joined)
top5 = reviewer.get_top_reviewers(5)
reviewer.analyze_reviewer_diversity()
```

### `analysis/duplicate_detector.py` - Find Duplicates
```python
detector = DuplicateDetector(df_joined)
dupes, metrics = detector.analyze_single_category()
# Returns: duplicate_pairs DataFrame, metrics dict
```

### `analysis/temporal_comparator.py` - Compare Periods
```python
comparator = TemporalComparator(df_joined)
comparison = comparator.compare_duplication_rates()
# Compares pre-2022 vs post-2022
```

### `visualization/__init__.py` - Plot Results
```python
viz = Visualizer()
viz.plot_timeline_growth(yearly_df)
viz.plot_duplication_comparison(comparison_df)
viz.plot_similarity_distribution(scores_df)
```

## 🔧 Common Tasks

### Change Target Category
```python
# In src/config/settings.py
ANALYSIS_CONFIG["lsh"]["target_category"] = "All Beauty"
```

### Reduce Processing Time
```python
# In src/config/settings.py
PERFORMANCE_CONFIG["sampling_rates"]["lsh_analysis"] = 0.01  # 1% sample
```

### Adjust Fraud Detection Sensitivity
```python
# In src/config/settings.py
ANALYSIS_CONFIG["lsh"]["similarity_threshold"] = 0.2  # Lower = more sensitive
```

### Run Single Analysis
```python
from src.analysis import TimelineAnalyzer
from src.data import DataLoader, DataCleaner

spark = SparkSessionManager.get_or_create_session()
loader = DataLoader(spark)
df_reviews, _ = loader.load_all()
clean_df = DataCleaner.clean_reviews(df_reviews)

# Run only timeline analysis
timeline = TimelineAnalyzer(clean_df)
timeline.analyze_yearly_growth()
```

## 📖 Documentation Files

| File | Purpose | Read Time |
|------|---------|-----------|
| [README.md](README.md) | Project overview & features | 10 min |
| [SETUP.md](docs/SETUP.md) | Installation guide | 15 min |
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | System design | 20 min |
| [PROJECT_REFACTORING.md](docs/PROJECT_REFACTORING.md) | What changed | 15 min |
| [FILE_STRUCTURE.md](docs/FILE_STRUCTURE.md) | Directory layout | 10 min |

## 🎯 Analysis Tasks (What Each Does)

| Task | Module | Output |
|------|--------|--------|
| 1. Timeline | `timeline_analyzer.py` | YoY growth, spikes |
| 2. Top Products | `product_analyzer.py` | Top 10 products |
| 3. Categories | `product_analyzer.py` | Category distribution |
| 4. Product Stats | `product_analyzer.py` | Ratings, prices, correlation |
| 5. Sentiment Words | `text_analyzer.py` | Common words 5★ vs 1★ |
| 6. Active Reviewers | `reviewer_analyzer.py` | Top reviewers, diversity |
| 7. Duplicates | `duplicate_detector.py` | Similar reviews (LSH) |
| 8. Temporal Compare | `temporal_comparator.py` | Pre-2022 vs post-2022 |

## 🐛 Troubleshooting

### Java not found
```bash
export JAVA_HOME=$(java -XshowSettings:properties -version 2>&1 | grep 'java.home' | awk '{print $NF}')
```

### PySpark import error
```bash
pip install --upgrade pyspark
```

### GCS credentials error
```bash
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/credentials.json
```

### Out of memory
```python
# Reduce sampling in config/settings.py
PERFORMANCE_CONFIG["sampling_rates"]["lsh_analysis"] = 0.005
```

## 📊 Expected Results

### Timeline Analysis Output
```
=== 1. Yearly Total Review Volume ===
review_year  Total_Reviews    YoY_Growth_(%)
1998         20               NaN
...
2018         5,764,309        -8.5
```

### Top Products Output
```
+----------+-------+
|product_id| count |
+----------+-------+
|B0123456  | 43,521|
|B0654321  | 41,298|
...
```

### Duplicate Detection Output
```
=== Duplication Detection Results ===
Total reviews: 10,000
Duplicate pairs found: 150
Duplication rate: 1.50%
```

## 💾 File Locations

```
Project Root:
├── src/              ← All Python code
├── notebooks/        ← Jupyter examples
├── docs/             ← Documentation
├── main.py           ← Run this
├── requirements.txt  ← Dependencies
└── README.md         ← Start here
```

## 🔗 Useful Commands

```bash
# Verify setup
python -c "from src.spark_utils import SparkSessionManager; print('✓ OK')"

# Run specific analysis
python main.py  # Full pipeline

# View Spark UI (while running)
# Opens at localhost:4040

# Check dependencies
pip list | grep pyspark

# Clear cache
rm -rf ~/spark-warehouse metastore_db

# Run with profiling
python -m cProfile -s cumulative main.py > profile.txt
```

## 🎓 Learning Path

**Beginner** (Just run it):
1. Install dependencies
2. Run `python main.py`
3. Read README.md

**Intermediate** (Modify & customize):
1. Read SETUP.md
2. Change parameters in `config/settings.py`
3. Run specific analysis from Python

**Advanced** (Extend & contribute):
1. Study ARCHITECTURE.md
2. Understand data flow
3. Add new analyzer class
4. Submit pull request

## 📈 Performance Tips

**For Speed**:
- Reduce sample rate: `0.01` (1%)
- Reduce vocab size: `5000`
- Reduce hash tables: `3`

**For Accuracy**:
- Increase sample rate: `0.05` (5%)
- Lower similarity threshold: `0.2`
- Increase hash tables: `10`

## 🚀 Next Steps

1. ✅ Clone repository
2. ✅ Install dependencies
3. ✅ Run `python main.py`
4. ✅ Explore results
5. ✅ Customize parameters
6. ✅ Push to GitHub
7. ✅ Add to portfolio

## 📞 Quick Help

**"How do I run everything?"**
```bash
python main.py
```

**"How do I use just one analysis?"**
```python
from src.analysis import TimelineAnalyzer
timeline = TimelineAnalyzer(clean_df)
timeline.analyze_yearly_growth()
```

**"How do I change settings?"**
Edit `src/config/settings.py`

**"Where's the documentation?"**
In `docs/` folder:
- SETUP.md - How to install
- ARCHITECTURE.md - How it works
- README.md - What it does

**"Is it production ready?"**
Yes! Enterprise-grade code for:
- Portfolio
- Interviews
- GitHub showcase
- Research

---

**Pro Tip**: Copy this file and keep it open while working. It's your quick reference!

**Last Updated**: January 2026 ✅
