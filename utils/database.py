"""
Database utilities for DATASAGE
"""
import os
from typing import Dict, List, Optional, Any
from sqlalchemy import create_engine, text, inspect
from sqlalchemy.exc import SQLAlchemyError
import pandas as pd
from agent.config import AgentConfig

class DatabaseManager:
    """Manages database connections and operations"""
    
    def __init__(self, connection_string: Optional[str] = None):
        self.connection_string = connection_string or AgentConfig.DATABASE_URL
        self.engine = None
        self.inspector = None
        
    def connect(self, host: str, port: int, database: str, username: str, password: str) -> bool:
        """Establish database connection"""
        try:
            connection_string = f"postgresql://{username}:{password}@{host}:{port}/{database}"
            self.engine = create_engine(connection_string)
            self.inspector = inspect(self.engine)
            self.connection_string = connection_string
            
            # Test connection
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            return True
            
        except SQLAlchemyError as e:
            print(f"Database connection failed: {e}")
            return False
    
    def get_schema_info(self) -> Dict[str, Any]:
        """Get database schema information"""
        if not self.engine or not self.inspector:
            raise ValueError("Database not connected")
        
        schema_info = {
            "tables": {},
            "total_tables": 0
        }
        
        try:
            tables = self.inspector.get_table_names()
            schema_info["total_tables"] = len(tables)
            
            for table_name in tables:
                columns = self.inspector.get_columns(table_name)
                primary_keys = self.inspector.get_pk_constraint(table_name)
                foreign_keys = self.inspector.get_foreign_keys(table_name)
                
                schema_info["tables"][table_name] = {
                    "columns": [
                        {
                            "name": col["name"],
                            "type": str(col["type"]),
                            "nullable": col["nullable"]
                        }
                        for col in columns
                    ],
                    "primary_keys": primary_keys.get("constrained_columns", []),
                    "foreign_keys": foreign_keys,
                    "sample_data": self._get_sample_data(table_name)
                }
                
        except SQLAlchemyError as e:
            print(f"Error getting schema info: {e}")
            
        return schema_info
    
    def _get_sample_data(self, table_name: str, limit: int = 5) -> List[Dict]:
        """Get sample data from a table"""
        try:
            query = f"SELECT * FROM {table_name} LIMIT {limit}"
            with self.engine.connect() as conn:
                result = conn.execute(text(query))
                return [dict(row._mapping) for row in result]
        except SQLAlchemyError:
            return []
    
    def execute_query(self, query: str) -> pd.DataFrame:
        """Execute SQL query and return results as DataFrame"""
        if not self.engine:
            raise ValueError("Database not connected")
        
        try:
            return pd.read_sql(query, self.engine)
        except SQLAlchemyError as e:
            raise ValueError(f"Query execution failed: {e}")
    
    def get_table_info(self, table_name: str) -> Dict[str, Any]:
        """Get detailed information about a specific table"""
        if not self.inspector:
            raise ValueError("Database not connected")
        
        try:
            columns = self.inspector.get_columns(table_name)
            return {
                "table_name": table_name,
                "columns": [
                    {
                        "name": col["name"],
                        "type": str(col["type"]),
                        "nullable": col["nullable"],
                        "default": col.get("default")
                    }
                    for col in columns
                ],
                "sample_data": self._get_sample_data(table_name)
            }
        except SQLAlchemyError as e:
            raise ValueError(f"Error getting table info: {e}")
    
    def close(self):
        """Close database connection"""
        if self.engine:
            self.engine.dispose()

# Global database manager instance
db_manager = DatabaseManager()
