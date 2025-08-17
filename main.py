"""
Main FastAPI application for DATASAGE
"""
import os
import shutil
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
from agent.config import AgentConfig
from agent.agent import data_sage_agent
from utils.database import db_manager
from utils.visualization import viz_manager
from agent.memory import memory_manager

# Initialize FastAPI app
app = FastAPI(
    title="DATASAGE - AI Data Analysis Agent",
    description="An intelligent data analysis agent built with FastAPI and LangChain",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request/response
class QuestionRequest(BaseModel):
    question: str
    session_id: str
    data_source: Optional[str] = None

class QuestionResponse(BaseModel):
    answer: str
    confidence: float
    data_source: Optional[str]
    query_executed: str
    visualization: str
    raw_data: Dict[str, Any]
    session_id: str
    error: Optional[str] = None

class DatabaseConnectionRequest(BaseModel):
    host: str
    port: int
    database: str
    username: str
    password: str

class DatabaseConnectionResponse(BaseModel):
    success: bool
    message: str
    schema_info: Optional[Dict[str, Any]] = None

class UploadResponse(BaseModel):
    filename: str
    size: int
    columns: List[str]
    rows: int
    message: str

class SessionInfo(BaseModel):
    session_id: str
    created_at: str
    last_activity: str
    message_count: int
    data_sources: List[str]

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "DATASAGE",
        "version": "1.0.0"
    }

# Upload CSV endpoint
@app.post("/upload", response_model=UploadResponse)
async def upload_csv(file: UploadFile = File(...)):
    """Upload a CSV file for analysis"""
    try:
        # Validate file type
        if not file.filename.endswith('.csv'):
            raise HTTPException(status_code=400, detail="Only CSV files are supported")
        
        # Check file size
        if file.size > AgentConfig.MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail="File too large")
        
        # Create data directory if it doesn't exist
        os.makedirs(AgentConfig.DATA_DIR, exist_ok=True)
        
        # Save file
        file_path = os.path.join(AgentConfig.DATA_DIR, file.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # Read and validate CSV
        try:
            df = pd.read_csv(file_path)
            columns = list(df.columns)
            rows = len(df)
        except Exception as e:
            # Remove invalid file
            os.remove(file_path)
            raise HTTPException(status_code=400, detail=f"Invalid CSV file: {str(e)}")
        
        return UploadResponse(
            filename=file.filename,
            size=file.size,
            columns=columns,
            rows=rows,
            message=f"Successfully uploaded {file.filename} with {rows} rows and {len(columns)} columns"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

# Database connection endpoint
@app.post("/connect", response_model=DatabaseConnectionResponse)
async def connect_database(request: DatabaseConnectionRequest):
    """Connect to a PostgreSQL database"""
    try:
        success = db_manager.connect(
            host=request.host,
            port=request.port,
            database=request.database,
            username=request.username,
            password=request.password
        )
        
        if success:
            schema_info = db_manager.get_schema_info()
            return DatabaseConnectionResponse(
                success=True,
                message=f"Successfully connected to database '{request.database}'",
                schema_info=schema_info
            )
        else:
            return DatabaseConnectionResponse(
                success=False,
                message="Failed to connect to database. Please check your credentials."
            )
            
    except Exception as e:
        return DatabaseConnectionResponse(
            success=False,
            message=f"Connection error: {str(e)}"
        )

# Ask question endpoint
@app.post("/ask", response_model=QuestionResponse)
async def ask_question(request: QuestionRequest):
    """Ask a question and get AI-powered insights"""
    try:
        # Validate configuration
        AgentConfig.validate_config()
        
        # Process the question through the agent
        response = data_sage_agent.process_question(
            question=request.question,
            session_id=request.session_id,
            data_source=request.data_source
        )
        
        return QuestionResponse(**response)
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")

# Get available data sources
@app.get("/data-sources")
async def get_data_sources():
    """Get list of available data sources"""
    try:
        sources = data_sage_agent.get_available_data_sources()
        return {
            "data_sources": sources,
            "count": len(sources)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get data sources: {str(e)}")

# Get session history
@app.get("/session/{session_id}/history")
async def get_session_history(session_id: str):
    """Get conversation history for a session"""
    try:
        history = data_sage_agent.get_session_history(session_id)
        session_info = memory_manager.get_session_info(session_id)
        
        return {
            "session_id": session_id,
            "history": history,
            "session_info": session_info
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get session history: {str(e)}")

# Get all sessions
@app.get("/sessions")
async def get_all_sessions():
    """Get information about all active sessions"""
    try:
        sessions = memory_manager.get_all_sessions()
        return {
            "sessions": sessions,
            "count": len(sessions)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get sessions: {str(e)}")

# Clear session
@app.delete("/session/{session_id}")
async def clear_session(session_id: str):
    """Clear memory for a specific session"""
    try:
        memory_manager.clear_session(session_id)
        return {"message": f"Session {session_id} cleared successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear session: {str(e)}")

# Get database schema
@app.get("/database/schema")
async def get_database_schema():
    """Get database schema information"""
    try:
        if not db_manager.engine:
            raise HTTPException(status_code=400, detail="Database not connected")
        
        schema_info = db_manager.get_schema_info()
        return schema_info
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get schema: {str(e)}")

# Get table info
@app.get("/database/table/{table_name}")
async def get_table_info(table_name: str):
    """Get detailed information about a specific table"""
    try:
        if not db_manager.engine:
            raise HTTPException(status_code=400, detail="Database not connected")
        
        table_info = db_manager.get_table_info(table_name)
        return table_info
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get table info: {str(e)}")

# Execute SQL query
@app.post("/database/query")
async def execute_sql_query(query: str):
    """Execute a SQL query"""
    try:
        if not db_manager.engine:
            raise HTTPException(status_code=400, detail="Database not connected")
        
        result_df = db_manager.execute_query(query)
        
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
            "query": query
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Query execution failed: {str(e)}")

# Create custom visualization
@app.post("/visualize")
async def create_visualization(
    chart_type: str,
    data_source: str,
    x_col: Optional[str] = None,
    y_col: Optional[str] = None,
    title: Optional[str] = None
):
    """Create a custom visualization"""
    try:
        parameters = {
            "x_col": x_col,
            "y_col": y_col,
            "title": title or f"{chart_type.title()} Chart"
        }
        
        # Remove None values
        parameters = {k: v for k, v in parameters.items() if v is not None}
        
        result = visualization_tool._run(json.dumps({
            "chart_type": chart_type,
            "data_source": data_source,
            "parameters": parameters
        }))
        
        if isinstance(result, str):
            return {"error": result}
        
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Visualization failed: {str(e)}")

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize the application on startup"""
    try:
        # Validate configuration
        AgentConfig.validate_config()
        print("✅ DATASAGE initialized successfully")
        print(f"📊 Data directory: {AgentConfig.DATA_DIR}")
        print(f"🤖 Using model: {AgentConfig.OPENAI_MODEL}")
    except Exception as e:
        print(f"❌ Initialization failed: {e}")
        raise

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    try:
        # Close database connections
        db_manager.close()
        print("🔌 Database connections closed")
    except Exception as e:
        print(f"⚠️ Shutdown warning: {e}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
