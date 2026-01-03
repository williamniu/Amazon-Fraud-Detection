"""
Visualization module for generating plots and charts.

Provides utilities for visualizing analysis results including
timeline trends, distributions, and comparisons.
"""

import matplotlib.pyplot as plt
import pandas as pd
import io
from IPython.display import Image, display
from src.config import VISUALIZATION_CONFIG


class Visualizer:
    """
    Creates visualizations for analysis results.
    
    Handles:
    - Histogram plots
    - Time series charts
    - Comparison plots
    - Distribution analysis
    """
    
    def __init__(self):
        """Initialize Visualizer with configuration."""
        self.figure_size = VISUALIZATION_CONFIG["figure_size"]
        self.figure_dpi = VISUALIZATION_CONFIG["figure_dpi"]
        self.colors = VISUALIZATION_CONFIG["colors"]
        self.hist_bins = VISUALIZATION_CONFIG["plots"]["hist_bins"]
    
    def plot_similarity_distribution(
        self, similarity_scores: pd.DataFrame,
        title: str = "Distribution of Review Similarity"
    ):
        """
        Plot histogram of similarity scores.
        
        Args:
            similarity_scores: DataFrame with similarity scores
            title: Plot title
        """
        plt.figure(figsize=self.figure_size)
        plt.hist(
            similarity_scores['similarity'],
            bins=self.hist_bins,
            color=self.colors["success"],
            edgecolor='black',
            alpha=0.7
        )
        plt.title(title, fontsize=12, fontweight='bold')
        plt.xlabel("Jaccard Similarity Score (1.0 = Identical)")
        plt.ylabel("Number of Pairs")
        plt.grid(axis='y', alpha=0.3)
        
        self._display_plot()
    
    def plot_duplication_comparison(
        self, comparison_df: pd.DataFrame,
        title: str = "Duplication Rate Comparison"
    ):
        """
        Plot comparison of duplication rates across periods.
        
        Args:
            comparison_df: DataFrame with comparison metrics
            title: Plot title
        """
        plt.figure(figsize=self.figure_size)
        bars = plt.bar(
            comparison_df['Period'],
            comparison_df['Duplication_Rate_%'],
            color=[self.colors["primary"], self.colors["secondary"]],
            edgecolor='black',
            alpha=0.7
        )
        
        plt.title(title, fontsize=12, fontweight='bold')
        plt.ylabel("Duplication Rate (%)")
        plt.ylim(0, max(comparison_df['Duplication_Rate_%']) * 1.3 + 0.1)
        
        # Add value labels on bars
        for bar in bars:
            yval = bar.get_height()
            plt.text(
                bar.get_x() + bar.get_width()/2, yval,
                f"{yval:.2f}%",
                va='bottom', ha='center', fontweight='bold'
            )
        
        plt.tight_layout()
        self._display_plot()
    
    def plot_timeline_growth(
        self, yearly_df: pd.DataFrame,
        title: str = "Year-over-Year Review Growth"
    ):
        """
        Plot yearly review growth over time.
        
        Args:
            yearly_df: DataFrame with yearly statistics
            title: Plot title
        """
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(self.figure_size[0], 10))
        
        # Plot 1: Absolute review counts
        ax1.bar(
            yearly_df.index,
            yearly_df['Total_Reviews'],
            color=self.colors["primary"],
            alpha=0.7,
            edgecolor='black'
        )
        ax1.set_title("Yearly Total Review Volume", fontweight='bold')
        ax1.set_ylabel("Review Count")
        ax1.grid(axis='y', alpha=0.3)
        
        # Plot 2: Growth rate
        ax2.plot(
            yearly_df.index[1:],
            yearly_df['YoY_Growth_(%)'][1:],
            marker='o',
            color=self.colors["secondary"],
            linewidth=2,
            markersize=6
        )
        ax2.set_title("Year-over-Year Growth Rate", fontweight='bold')
        ax2.set_ylabel("Growth Rate (%)")
        ax2.set_xlabel("Year")
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        self._display_plot()
    
    def _display_plot(self):
        """
        Display plot in Jupyter notebook.
        
        Converts matplotlib figure to PNG and displays via IPython.
        """
        try:
            buf = io.BytesIO()
            plt.savefig(buf, format='png', bbox_inches='tight', dpi=self.figure_dpi)
            buf.seek(0)
            display(Image(data=buf.read(), format='png'))
            plt.close()
        except Exception as e:
            print(f"Warning: Could not display plot: {str(e)}")
            plt.close()
