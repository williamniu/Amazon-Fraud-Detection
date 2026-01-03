"""
Duplicate detection module using MinHash LSH algorithm.

Detects potentially fraudulent reviews by identifying highly similar text
using Locality Sensitive Hashing (LSH) with MinHash.
"""

from pyspark.sql import DataFrame
from pyspark.sql.functions import (
    col, split, size, udf
)
from pyspark.sql.types import BooleanType
from pyspark.ml.feature import Tokenizer, NGram, CountVectorizer, MinHashLSH
from pyspark.ml import Pipeline
import pandas as pd
from src.config import ANALYSIS_CONFIG


class DuplicateDetector:
    """
    Detects duplicate/similar reviews using MinHash LSH.
    
    Uses N-gram based text vectorization combined with Locality Sensitive
    Hashing to efficiently find similar reviews.
    """
    
    def __init__(self, df_joined: DataFrame):
        """
        Initialize DuplicateDetector.
        
        Args:
            df_joined: Joined DataFrame with reviews and metadata
        """
        self.df_joined = df_joined
        self.lsh_config = ANALYSIS_CONFIG["lsh"]
    
    def prepare_category_data(self, target_category: str = None) -> DataFrame:
        """
        Prepare data for a specific category.
        
        Args:
            target_category: Category name (default: from config)
            
        Returns:
            DataFrame: Filtered and prepared data
        """
        if target_category is None:
            target_category = self.lsh_config["target_category"]
        
        print(f"\nPreparing data for category: {target_category}")
        
        min_words = self.lsh_config["min_words_per_review"]
        
        df_prepared = self.df_joined.filter(
            col("main_category") == target_category
        ).filter(
            col("review_text").isNotNull()
        ).filter(
            size(split(col("review_text"), " ")) >= min_words
        )
        
        print(f"✓ Prepared {df_prepared.count()} reviews for analysis")
        return df_prepared
    
    def build_vectorization_pipeline(self) -> Pipeline:
        """
        Build NLP pipeline for text vectorization.
        
        Returns:
            Pipeline: Spark ML Pipeline with tokenizer, n-grams, and count vectorizer
        """
        ngram_size = self.lsh_config["ngram_size"]
        vocab_size = self.lsh_config["vocab_size"]
        min_doc_freq = self.lsh_config["min_doc_freq"]
        
        tokenizer = Tokenizer(inputCol="review_text", outputCol="words")
        ngram = NGram(n=ngram_size, inputCol="words", outputCol="ngrams")
        cv = CountVectorizer(
            inputCol="ngrams",
            outputCol="features",
            vocabSize=vocab_size,
            minDF=min_doc_freq
        )
        
        pipeline = Pipeline(stages=[tokenizer, ngram, cv])
        return pipeline
    
    def vectorize_text(
        self, df_prepared: DataFrame, pipeline_model
    ) -> DataFrame:
        """
        Apply vectorization to review text.
        
        Args:
            df_prepared: Prepared DataFrame
            pipeline_model: Fitted pipeline model
            
        Returns:
            DataFrame: Vectorized features
        """
        print("Vectorizing text...")
        df_vectorized = pipeline_model.transform(df_prepared)
        
        # Filter out empty vectors
        check_non_zero = udf(lambda v: v.numNonzeros() > 0, BooleanType())
        df_clean_vectors = df_vectorized.filter(
            check_non_zero(col("features"))
        )
        
        df_clean_vectors.cache()
        clean_count = df_clean_vectors.count()
        print(f"✓ Clean vectors ready: {clean_count}")
        
        return df_clean_vectors
    
    def detect_duplicates(
        self, df_clean_vectors: DataFrame
    ) -> tuple:
        """
        Detect duplicate/similar reviews using MinHash LSH.
        
        Args:
            df_clean_vectors: Vectorized review data
            
        Returns:
            tuple: (duplicates_df, metrics_dict)
        """
        print("Fitting MinHash LSH model...")
        
        num_hash_tables = self.lsh_config["num_hash_tables"]
        threshold = self.lsh_config["similarity_threshold"]
        
        lsh = MinHashLSH(
            inputCol="features",
            outputCol="hashes",
            numHashTables=num_hash_tables
        )
        
        model_lsh = lsh.fit(df_clean_vectors)
        hashed_df = model_lsh.transform(df_clean_vectors)
        
        print("Running similarity join...")
        dupes_df = model_lsh.approxSimilarityJoin(
            hashed_df, hashed_df, threshold, distCol="JaccardDistance"
        ).filter("datasetA.user_id != datasetB.user_id")
        
        total_vectors = df_clean_vectors.count()
        duplicate_pairs = dupes_df.count()
        duplication_rate = (duplicate_pairs / total_vectors) * 100 if total_vectors > 0 else 0
        
        metrics = {
            "total_reviews": total_vectors,
            "duplicate_pairs": duplicate_pairs,
            "duplication_rate": duplication_rate,
        }
        
        print(f"\n=== Duplication Detection Results ===")
        print(f"Total reviews: {total_vectors}")
        print(f"Duplicate pairs found: {duplicate_pairs}")
        print(f"Duplication rate: {duplication_rate:.2f}%")
        
        return dupes_df, metrics
    
    def analyze_single_category(self, target_category: str = None) -> tuple:
        """
        Run complete duplicate detection pipeline for a single category.
        
        Args:
            target_category: Category name (default: from config)
            
        Returns:
            tuple: (duplicates_df, metrics_dict)
        """
        print(f"\n{'='*70}")
        print(f"DUPLICATE DETECTION: {target_category or self.lsh_config['target_category']}")
        print(f"{'='*70}")
        
        df_prepared = self.prepare_category_data(target_category)
        
        if df_prepared.count() == 0:
            print("✗ No data available for analysis")
            return None, {}
        
        pipeline = self.build_vectorization_pipeline()
        print("Fitting vectorization pipeline...")
        pipeline_model = pipeline.fit(df_prepared)
        
        df_clean_vectors = self.vectorize_text(df_prepared, pipeline_model)
        
        if df_clean_vectors.count() == 0:
            print("✗ No valid vectors after cleaning")
            return None, {}
        
        dupes_df, metrics = self.detect_duplicates(df_clean_vectors)
        
        return dupes_df, metrics
