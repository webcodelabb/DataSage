"""
LangChain tools for DATASAGE
"""
from typing import Dict, List, Any, Optional
from langchain.tools import BaseTool
from langchain.schema import HumanMessage
import pandas as pd
import json
import re
from utils.database import db_manager
from utils.visualization import viz_manager
from agent.memory import memory_manager

class PandasAnalysisTool(BaseTool):
    """Tool for pandas data analysis operations"""
    
    name = "pandas_analysis"
    description = """
    Use this tool to analyze CSV data using pandas operations.
    Input should be a JSON string with:
    - 'operation': The pandas operation to perform (e.g., 'groupby', 'describe', 'correlation')
    - 'data_source': The CSV file name to analyze
    - 'parameters': Additional parameters for the operation
    """
    
    def _run(self, query: str) -> str:
        """Execute pandas analysis operation"""
        try:
            # Parse the query
            if isinstance(query, str):
                params = json.loads(query)
            else:
                params = query
            
            operation = params.get('operation', '')
            data_source = params.get('data_source', '')
            parameters = params.get('parameters', {})
            
            # Load the CSV data
            csv_path = f"data/{data_source}"
            if not data_source or not csv_path.endswith('.csv'):
                return "Error: Invalid data source. Please provide a CSV file name."
            
            try:
                df = pd.read_csv(csv_path)
            except FileNotFoundError:
                return f"Error: CSV file '{data_source}' not found in data directory."
            
            # Execute the operation
            result = self._execute_operation(df, operation, parameters)
            
            # Generate visualization if appropriate
            visualization = ""
            if operation in ['groupby', 'correlation', 'distribution']:
                visualization = viz_manager.auto_visualize(result)
            
            return {
                "result": result.to_dict() if hasattr(result, 'to_dict') else str(result),
                "data_shape": df.shape,
                "columns": list(df.columns),
                "visualization": visualization,
                "operation": operation
            }
            
        except Exception as e:
            return f"Error in pandas analysis: {str(e)}"
    
    def _execute_operation(self, df: pd.DataFrame, operation: str, parameters: Dict) -> pd.DataFrame:
        """Execute specific pandas operation"""
        if operation == 'describe':
            return df.describe()
        
        elif operation == 'head':
            n = parameters.get('n', 5)
            return df.head(n)
        
        elif operation == 'tail':
            n = parameters.get('n', 5)
            return df.tail(n)
        
        elif operation == 'groupby':
            group_col = parameters.get('group_column')
            agg_col = parameters.get('aggregate_column')
            agg_func = parameters.get('aggregate_function', 'sum')
            
            if not group_col or not agg_col:
                return pd.DataFrame({"error": "group_column and aggregate_column are required"})
            
            grouped = df.groupby(group_col)[agg_col].agg(agg_func).reset_index()
            return grouped.sort_values(agg_col, ascending=False)
        
        elif operation == 'correlation':
            numeric_cols = df.select_dtypes(include=['int64', 'float64']).columns
            if len(numeric_cols) < 2:
                return pd.DataFrame({"error": "Need at least 2 numeric columns for correlation"})
            return df[numeric_cols].corr()
        
        elif operation == 'distribution':
            column = parameters.get('column')
            if not column or column not in df.columns:
                return pd.DataFrame({"error": f"Column '{column}' not found"})
            return df[column].value_counts().reset_index()
        
        elif operation == 'filter':
            column = parameters.get('column')
            value = parameters.get('value')
            operator = parameters.get('operator', '==')
            
            if not column or column not in df.columns:
                return pd.DataFrame({"error": f"Column '{column}' not found"})
            
            if operator == '==':
                return df[df[column] == value]
            elif operator == '>':
                return df[df[column] > value]
            elif operator == '<':
                return df[df[column] < value]
            elif operator == '>=':
                return df[df[column] >= value]
            elif operator == '<=':
                return df[df[column] <= value]
            else:
                return pd.DataFrame({"error": f"Unsupported operator: {operator}"})
        
        else:
            return pd.DataFrame({"error": f"Unsupported operation: {operation}"})

class SQLDatabaseTool(BaseTool):
    """Tool for SQL database operations"""
    
    name = "sql_database"
    description = """
    Use this tool to query PostgreSQL database.
    Input should be a JSON string with:
    - 'query': The SQL query to execute
    - 'operation': Optional operation type (e.g., 'query', 'schema', 'tables')
    """
    
    def _run(self, query: str) -> str:
        """Execute SQL database operation"""
        try:
            # Parse the query
            if isinstance(query, str):
                params = json.loads(query)
            else:
                params = query
            
            operation = params.get('operation', 'query')
            sql_query = params.get('query', '')
            
            if operation == 'query':
                if not sql_query:
                    return "Error: SQL query is required"
                
                # Execute the query
                result_df = db_manager.execute_query(sql_query)
                
                # Generate visualization if appropriate
                visualization = ""
                if len(result_df.columns) == 2 and len(result_df) <= 20:
                    visualization = viz_manager.create_bar_chart(
                        result_df, result_df.columns[0], result_df.columns[1]
                    )
                
                return {
                    "result": result_df.to_dict('records'),
                    "shape": result_df.shape,
                    "columns": list(result_df.columns),
                    "visualization": visualization,
                    "query": sql_query
                }
            
            elif operation == 'schema':
                schema_info = db_manager.get_schema_info()
                return {
                    "schema": schema_info,
                    "total_tables": schema_info["total_tables"]
                }
            
            elif operation == 'tables':
                if not db_manager.inspector:
                    return "Error: Database not connected"
                
                tables = db_manager.inspector.get_table_names()
                return {
                    "tables": tables,
                    "count": len(tables)
                }
            
            else:
                return f"Error: Unsupported operation: {operation}"
                
        except Exception as e:
            return f"Error in SQL operation: {str(e)}"

class DataSummarizerTool(BaseTool):
    """Tool for summarizing analysis results in natural language"""
    
    name = "data_summarizer"
    description = """
    Use this tool to convert analysis results into natural language insights.
    Input should be a JSON string with:
    - 'data': The analysis result data
    - 'question': The original user question
    - 'operation': The operation that was performed
    """
    
    def _run(self, query: str) -> str:
        """Summarize analysis results"""
        try:
            # Parse the query
            if isinstance(query, str):
                params = json.loads(query)
            else:
                params = query
            
            data = params.get('data', {})
            question = params.get('question', '')
            operation = params.get('operation', '')
            
            # Generate natural language summary
            summary = self._generate_summary(data, question, operation)
            
            return {
                "summary": summary,
                "confidence": self._calculate_confidence(data),
                "key_insights": self._extract_key_insights(data)
            }
            
        except Exception as e:
            return f"Error in summarization: {str(e)}"
    
    def _generate_summary(self, data: Dict, question: str, operation: str) -> str:
        """Generate natural language summary"""
        if isinstance(data, dict) and 'error' in data:
            return f"Analysis failed: {data['error']}"
        
        if operation == 'groupby':
            if 'result' in data and isinstance(data['result'], list) and len(data['result']) > 0:
                top_result = data['result'][0]
                return f"The top result shows {top_result}"
        
        elif operation == 'correlation':
            return "Correlation analysis completed. Check the correlation matrix for relationships between variables."
        
        elif operation == 'describe':
            return "Statistical summary generated. The data shows various statistical measures for each numeric column."
        
        else:
            return f"Analysis completed using {operation}. Results are available in the data."
    
    def _calculate_confidence(self, data: Dict) -> float:
        """Calculate confidence score for the analysis"""
        # Simple confidence calculation based on data quality
        if isinstance(data, dict) and 'error' in data:
            return 0.0
        
        if 'result' in data and data['result']:
            return 0.9
        
        return 0.7
    
    def _extract_key_insights(self, data: Dict) -> List[str]:
        """Extract key insights from the data"""
        insights = []
        
        if isinstance(data, dict):
            if 'shape' in data:
                insights.append(f"Dataset has {data['shape'][0]} rows and {data['shape'][1]} columns")
            
            if 'result' in data and isinstance(data['result'], list) and len(data['result']) > 0:
                insights.append(f"Analysis returned {len(data['result'])} results")
        
        return insights

class VisualizationTool(BaseTool):
    """Tool for creating custom visualizations"""
    
    name = "visualization"
    description = """
    Use this tool to create specific visualizations.
    Input should be a JSON string with:
    - 'chart_type': Type of chart (bar, line, pie, histogram, scatter)
    - 'data_source': Source of data (CSV file or database table)
    - 'parameters': Chart parameters (x_col, y_col, title, etc.)
    """
    
    def _run(self, query: str) -> str:
        """Create visualization"""
        try:
            # Parse the query
            if isinstance(query, str):
                params = json.loads(query)
            else:
                params = query
            
            chart_type = params.get('chart_type', 'bar')
            data_source = params.get('data_source', '')
            parameters = params.get('parameters', {})
            
            # Load data
            if data_source.endswith('.csv'):
                df = pd.read_csv(f"data/{data_source}")
            else:
                # Assume it's a database table
                df = db_manager.execute_query(f"SELECT * FROM {data_source} LIMIT 1000")
            
            # Create visualization
            if chart_type == 'bar':
                viz = viz_manager.create_bar_chart(
                    df, parameters.get('x_col'), parameters.get('y_col'),
                    parameters.get('title', 'Bar Chart')
                )
            elif chart_type == 'line':
                viz = viz_manager.create_line_chart(
                    df, parameters.get('x_col'), parameters.get('y_col'),
                    parameters.get('title', 'Line Chart')
                )
            elif chart_type == 'pie':
                viz = viz_manager.create_pie_chart(
                    df, parameters.get('values_col'), parameters.get('labels_col'),
                    parameters.get('title', 'Pie Chart')
                )
            elif chart_type == 'histogram':
                viz = viz_manager.create_histogram(
                    df[parameters.get('column')],
                    parameters.get('title', 'Histogram')
                )
            elif chart_type == 'scatter':
                viz = viz_manager.create_scatter_plot(
                    df, parameters.get('x_col'), parameters.get('y_col'),
                    parameters.get('title', 'Scatter Plot')
                )
            else:
                return f"Error: Unsupported chart type: {chart_type}"
            
            return {
                "visualization": viz,
                "chart_type": chart_type,
                "data_source": data_source
            }
            
        except Exception as e:
            return f"Error in visualization: {str(e)}"

# Tool instances
pandas_tool = PandasAnalysisTool()
sql_tool = SQLDatabaseTool()
summarizer_tool = DataSummarizerTool()
visualization_tool = VisualizationTool()
