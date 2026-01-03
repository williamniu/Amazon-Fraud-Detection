# Installation & Setup Guide

## System Requirements

- **Python**: 3.7+ (3.9+ recommended)
- **Java**: OpenJDK 8 or 11 (required for Spark)
- **RAM**: 4GB minimum (8GB+ recommended)
- **Disk**: 5GB+ for Spark and dependencies
- **OS**: Linux, macOS, or Windows (with WSL2)

## Prerequisites Installation

### 1. Install Java

**macOS (Homebrew)**:
```bash
brew install openjdk@11
```

**Ubuntu/Debian**:
```bash
sudo apt-get update
sudo apt-get install openjdk-11-jdk
```

**Windows** (with WSL2):
```bash
sudo apt-get install openjdk-11-jdk
```

Verify installation:
```bash
java -version
```

### 2. Install Python 3.9+

**macOS**:
```bash
brew install python@3.9
```

**Ubuntu/Debian**:
```bash
sudo apt-get install python3.9 python3.9-venv python3.9-dev
```

Verify installation:
```bash
python3 --version
```

### 3. Install Apache Spark (Optional - PySpark handles it)

Download from [spark.apache.org](https://spark.apache.org/downloads.html):
```bash
# macOS
brew install apache-spark

# Manual download
wget https://archive.apache.org/dist/spark/spark-3.2.0/spark-3.2.0-bin-hadoop3.2.tgz
tar -xzf spark-3.2.0-bin-hadoop3.2.tgz
export SPARK_HOME=~/spark-3.2.0-bin-hadoop3.2
export PATH=$SPARK_HOME/bin:$PATH
```

### 4. Google Cloud Setup (For GCS Access)

```bash
# Install Google Cloud SDK
curl https://sdk.cloud.google.com | bash

# Initialize
gcloud init

# Authenticate
gcloud auth application-default login

# Set project
gcloud config set project YOUR_PROJECT_ID
```

## Project Setup

### Step 1: Clone Repository

```bash
git clone https://github.com/yourusername/amazon-fraud-detection.git
cd amazon-fraud-detection
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python3.9 -m venv venv

# Activate virtual environment
# macOS/Linux:
source venv/bin/activate

# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip setuptools wheel

# Install requirements
pip install -r requirements.txt

# For development (optional)
pip install -r requirements-dev.txt
```

**Installation time**: ~2-5 minutes

### Step 4: Verify Installation

```bash
# Check Python packages
python -c "import pyspark; print(f'PySpark {pyspark.__version__}')"
python -c "import pandas; print(f'Pandas {pandas.__version__}')"
python -c "import matplotlib; print(f'Matplotlib {matplotlib.__version__}')"

# Test Spark session
python -c "from src.spark_utils import SparkSessionManager; spark = SparkSessionManager.get_or_create_session(); print(f'Spark version: {spark.version}')"
```

## Configuration

### 1. Google Cloud Storage (GCS) Setup

Create a `.env` file in the project root:

```bash
# .env
GOOGLE_APPLICATION_CREDENTIALS=/path/to/gcs-credentials.json
GCS_BUCKET=your-bucket-name
PROJECT_ID=your-gcp-project-id
```

Load in Python:
```python
from dotenv import load_dotenv
load_dotenv()
```

### 2. Modify Analysis Parameters

Edit `src/config/settings.py` to customize:

```python
# Change target category for LSH analysis
ANALYSIS_CONFIG["lsh"]["target_category"] = "All Beauty"

# Adjust sampling rate for faster processing
PERFORMANCE_CONFIG["sampling_rates"]["lsh_analysis"] = 0.01  # 1% sample

# Change similarity threshold
ANALYSIS_CONFIG["lsh"]["similarity_threshold"] = 0.2
```

### 3. Local vs. Remote Data

For local testing with sample data:

```python
# In src/config/settings.py
DATA_CONFIG = {
    "reviews_path": "local/path/to/reviews.parquet",
    "metadata_path": "local/path/to/metadata.parquet",
}
```

## Running the Project

### Option 1: Full Pipeline

```bash
# Run complete analysis
python main.py

# Output will show:
# - Data loading progress
# - Analysis results
# - Visualization outputs
```

**Expected runtime**: 30-60 minutes (depending on data size and hardware)

### Option 2: Interactive Jupyter Notebook

```bash
# Start Jupyter server
jupyter notebook

# Open notebooks/analysis_notebook.py
# Run cells interactively
```

### Option 3: Custom Python Script

```python
from src.spark_utils import SparkSessionManager
from src.data import DataLoader, DataCleaner
from src.analysis import TimelineAnalyzer

# Initialize
spark = SparkSessionManager.get_or_create_session()

# Load data
loader = DataLoader(spark)
df_reviews, df_metadata = loader.load_all()

# Clean data
clean_df = DataCleaner.clean_reviews(df_reviews)

# Analyze
timeline = TimelineAnalyzer(clean_df)
yearly_stats = timeline.analyze_yearly_growth()
```

### Option 4: Command Line with Arguments

Create a script `run_analysis.py`:

```python
import argparse
from src.analysis import DuplicateDetector, TimelineAnalyzer

parser = argparse.ArgumentParser()
parser.add_argument('--category', default='Cell Phones & Accessories')
parser.add_argument('--task', choices=['timeline', 'duplicates'], required=True)
args = parser.parse_args()

if args.task == 'timeline':
    analyzer = TimelineAnalyzer(clean_df)
    analyzer.analyze_yearly_growth()
elif args.task == 'duplicates':
    detector = DuplicateDetector(df_joined)
    detector.analyze_single_category(args.category)
```

Run with:
```bash
python run_analysis.py --task duplicates --category "All Beauty"
```

## Troubleshooting

### Issue 1: Java Not Found

```bash
# Error: JAVA_HOME not set
export JAVA_HOME=$(java -XshowSettings:properties -version 2>&1 | grep 'java.home' | awk '{print $NF}')

# Verify
echo $JAVA_HOME
```

### Issue 2: PySpark Import Error

```bash
# Error: No module named pyspark
pip install --upgrade pyspark

# Or clear cache
pip cache purge
pip install -r requirements.txt
```

### Issue 3: GCS Credentials Error

```bash
# Set credentials explicitly
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account-key.json

# Test access
python -c "from google.cloud import storage; client = storage.Client()"
```

### Issue 4: Out of Memory

Reduce data size:
```python
# In main.py
df_sample = df_joined.sample(0.1)  # Use 10% of data
```

Or increase Spark memory:
```bash
export SPARK_DRIVER_MEMORY=4g
export SPARK_EXECUTOR_MEMORY=4g
```

### Issue 5: Slow Performance

Optimize configuration:

```python
# Reduce sampling rate
PERFORMANCE_CONFIG["sampling_rates"]["lsh_analysis"] = 0.005

# Reduce vocabulary size
ANALYSIS_CONFIG["lsh"]["vocab_size"] = 5000

# Reduce hash tables
ANALYSIS_CONFIG["lsh"]["num_hash_tables"] = 3
```

### Issue 6: Jupyter Kernel Not Found

```bash
# Install Jupyter kernel
python -m ipykernel install --user --name amazon-fraud-detection

# Restart Jupyter and select kernel
```

## Performance Tuning

### For Faster Execution

```python
# Reduce dataset size (in src/config/settings.py)
PERFORMANCE_CONFIG = {
    "sampling_rates": {
        "lsh_analysis": 0.01,  # 1% sample instead of 2%
        "correlation_analysis": 0.05,  # 5% instead of 10%
    }
}

# Skip expensive analyses
# Comment out temporal comparison in main.py
```

### For Better Accuracy

```python
# Increase sample size
"lsh_analysis": 0.05,  # 5% sample

# Lower similarity threshold
"similarity_threshold": 0.2,  # More sensitive

# Increase hash tables
"num_hash_tables": 10,  # Better collision handling
```

## Docker Setup (Optional)

Create `Dockerfile`:

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY . /app

# Install Java
RUN apt-get update && apt-get install -y openjdk-11-jdk

# Install Python dependencies
RUN pip install -r requirements.txt

CMD ["python", "main.py"]
```

Build and run:
```bash
docker build -t amazon-fraud-detection .
docker run amazon-fraud-detection
```

## Development Setup

### Install Development Tools

```bash
pip install -r requirements-dev.txt
```

### Code Quality Checks

```bash
# Format code
black src/

# Lint
flake8 src/

# Type checking
mypy src/

# Run tests
pytest tests/
```

### Pre-commit Hooks

```bash
# Install pre-commit
pip install pre-commit

# Setup hooks
pre-commit install

# Run manually
pre-commit run --all-files
```

## Next Steps

1. **Read the README** for project overview
2. **Review ARCHITECTURE.md** for design details
3. **Run `python main.py`** to execute full pipeline
4. **Explore notebooks/** for interactive examples
5. **Modify config/settings.py** to customize analysis

## Getting Help

- Check **README.md** for common questions
- Review **ARCHITECTURE.md** for system design
- Check **Troubleshooting** section above
- Open an issue on GitHub
- Email: your-email@example.com

## Useful Commands

```bash
# Check environment
python -c "import sys; print(sys.version)"
java -version
echo $SPARK_HOME

# Clear Spark cache
rm -rf ~/spark-warehouse metastore_db

# Monitor Spark UI
# Runs at localhost:4040 while Spark job is running

# Run with more verbosity
python -u main.py 2>&1 | tee output.log

# Profile execution
python -m cProfile -s cumulative main.py > profile.txt
```

## Security Notes

- **Never commit** `.env` or credentials to Git
- Use `.gitignore` for sensitive files
- Store credentials in environment variables or `.env`
- Rotate GCS service account keys regularly
- Use separate credentials for dev/prod

---

**Last Updated**: January 2026
**Setup Time**: ~10-15 minutes
