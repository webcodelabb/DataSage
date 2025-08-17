"""
Visualization utilities for DATASAGE
"""
import base64
import io
from typing import Optional, Dict, Any, List
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from agent.config import AgentConfig

class VisualizationManager:
    """Manages chart generation and visualization utilities"""
    
    def __init__(self):
        # Set matplotlib style
        plt.style.use(AgentConfig.DEFAULT_STYLE)
        self.figure_size = AgentConfig.DEFAULT_FIGURE_SIZE
    
    def create_bar_chart(self, data: pd.DataFrame, x_col: str, y_col: str, 
                        title: str = "Bar Chart", top_n: Optional[int] = None) -> str:
        """Create a bar chart and return as base64 string"""
        plt.figure(figsize=self.figure_size)
        
        if top_n:
            data = data.nlargest(top_n, y_col)
        
        sns.barplot(data=data, x=x_col, y=y_col)
        plt.title(title)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        return self._figure_to_base64()
    
    def create_line_chart(self, data: pd.DataFrame, x_col: str, y_col: str,
                         title: str = "Line Chart") -> str:
        """Create a line chart and return as base64 string"""
        plt.figure(figsize=self.figure_size)
        
        sns.lineplot(data=data, x=x_col, y=y_col)
        plt.title(title)
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        
        return self._figure_to_base64()
    
    def create_pie_chart(self, data: pd.DataFrame, values_col: str, labels_col: str,
                        title: str = "Pie Chart") -> str:
        """Create a pie chart and return as base64 string"""
        plt.figure(figsize=self.figure_size)
        
        plt.pie(data[values_col], labels=data[labels_col], autopct='%1.1f%%')
        plt.title(title)
        plt.axis('equal')
        
        return self._figure_to_base64()
    
    def create_histogram(self, data: pd.Series, title: str = "Histogram",
                        bins: int = 30) -> str:
        """Create a histogram and return as base64 string"""
        plt.figure(figsize=self.figure_size)
        
        plt.hist(data, bins=bins, edgecolor='black')
        plt.title(title)
        plt.xlabel(data.name if hasattr(data, 'name') else 'Value')
        plt.ylabel('Frequency')
        plt.tight_layout()
        
        return self._figure_to_base64()
    
    def create_scatter_plot(self, data: pd.DataFrame, x_col: str, y_col: str,
                           title: str = "Scatter Plot") -> str:
        """Create a scatter plot and return as base64 string"""
        plt.figure(figsize=self.figure_size)
        
        plt.scatter(data[x_col], data[y_col], alpha=0.6)
        plt.title(title)
        plt.xlabel(x_col)
        plt.ylabel(y_col)
        plt.tight_layout()
        
        return self._figure_to_base64()
    
    def create_correlation_heatmap(self, data: pd.DataFrame, 
                                 title: str = "Correlation Heatmap") -> str:
        """Create a correlation heatmap and return as base64 string"""
        plt.figure(figsize=(10, 8))
        
        # Calculate correlation matrix
        corr_matrix = data.corr()
        
        # Create heatmap
        sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0,
                   square=True, fmt='.2f')
        plt.title(title)
        plt.tight_layout()
        
        return self._figure_to_base64()
    
    def create_summary_dashboard(self, data: pd.DataFrame, 
                               numeric_columns: List[str]) -> str:
        """Create a summary dashboard with multiple charts"""
        fig, axes = plt.subplots(2, 2, figsize=(15, 12))
        
        # Distribution plots for numeric columns
        for i, col in enumerate(numeric_columns[:4]):
            row, col_idx = i // 2, i % 2
            if row < 2:
                axes[row, col_idx].hist(data[col].dropna(), bins=20, alpha=0.7)
                axes[row, col_idx].set_title(f'Distribution of {col}')
                axes[row, col_idx].set_xlabel(col)
        
        plt.tight_layout()
        return self._figure_to_base64()
    
    def auto_visualize(self, data: pd.DataFrame, analysis_type: str = "auto") -> str:
        """Automatically create appropriate visualization based on data and analysis"""
        if data.empty:
            return ""
        
        # Determine the best chart type based on data characteristics
        if analysis_type == "auto":
            if len(data.columns) == 2:
                # Two columns - could be bar, line, or scatter
                if data.iloc[:, 1].dtype in ['int64', 'float64']:
                    if len(data) <= 20:
                        return self.create_bar_chart(data, data.columns[0], data.columns[1])
                    else:
                        return self.create_line_chart(data, data.columns[0], data.columns[1])
                else:
                    return self.create_scatter_plot(data, data.columns[0], data.columns[1])
            
            elif len(data.columns) == 1:
                # Single column - histogram
                return self.create_histogram(data.iloc[:, 0])
            
            else:
                # Multiple columns - correlation heatmap for numeric data
                numeric_data = data.select_dtypes(include=['int64', 'float64'])
                if len(numeric_data.columns) > 1:
                    return self.create_correlation_heatmap(numeric_data)
        
        return ""
    
    def _figure_to_base64(self) -> str:
        """Convert matplotlib figure to base64 string"""
        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=300, bbox_inches='tight')
        buffer.seek(0)
        
        # Convert to base64
        img_str = base64.b64encode(buffer.getvalue()).decode()
        plt.close()  # Close the figure to free memory
        
        return img_str
    
    def create_interactive_chart(self, data: pd.DataFrame, chart_type: str = "bar",
                               x_col: str = None, y_col: str = None) -> Dict[str, Any]:
        """Create an interactive Plotly chart"""
        if data.empty:
            return {"error": "No data to visualize"}
        
        try:
            if chart_type == "bar":
                fig = px.bar(data, x=x_col, y=y_col, title=f"{y_col} by {x_col}")
            elif chart_type == "line":
                fig = px.line(data, x=x_col, y=y_col, title=f"{y_col} over {x_col}")
            elif chart_type == "scatter":
                fig = px.scatter(data, x=x_col, y=y_col, title=f"{y_col} vs {x_col}")
            elif chart_type == "histogram":
                fig = px.histogram(data, x=x_col, title=f"Distribution of {x_col}")
            else:
                fig = px.bar(data, x=x_col, y=y_col, title=f"{y_col} by {x_col}")
            
            # Convert to JSON for frontend rendering
            return {
                "chart_data": fig.to_json(),
                "chart_type": chart_type
            }
            
        except Exception as e:
            return {"error": f"Failed to create interactive chart: {str(e)}"}

# Global visualization manager instance
viz_manager = VisualizationManager()
