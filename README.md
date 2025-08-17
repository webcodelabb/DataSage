# 🧠 DATASAGE - AI Data Analysis Agent

An intelligent data analysis agent built with **Python, FastAPI, and LangChain** that can analyze structured data and provide insights in natural language with visualizations.

## 🚀 Features

- **📊 Data Input**: Upload CSV files or connect to PostgreSQL databases
- **🤖 AI Agent**: LangChain-powered agent with multiple analysis tools
- **📈 Visualizations**: Automatic chart generation with matplotlib/plotly
- **💬 Natural Language**: Get insights in plain English
- **🧠 Memory**: Agent remembers conversation context
- **🔄 Confidence Handling**: Automatic query reformulation for better results

## 🛠️ Installation

1. **Clone the repository**:
```bash
git clone <repository-url>
cd DataSage
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Set up environment variables**:
```bash
cp .env.example .env
# Edit .env with your OpenAI API key and database credentials
```

4. **Run the application**:
```bash
uvicorn main:app --reload
```

## 📋 Environment Variables

Create a `.env` file with:
```env
OPENAI_API_KEY=your_openai_api_key_here
DATABASE_URL=postgresql://user:password@localhost:5432/database
```

## 🎯 Usage Examples

### 1. Upload CSV Data
```bash
curl -X POST "http://localhost:8000/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@sales.csv"
```

### 2. Ask Questions
```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Which product had the highest revenue last quarter?",
    "session_id": "user123"
  }'
```

### 3. Connect to Database
```bash
curl -X POST "http://localhost:8000/connect" \
  -H "Content-Type: application/json" \
  -d '{
    "host": "localhost",
    "port": 5432,
    "database": "sales_db",
    "username": "user",
    "password": "password"
  }'
```

## 📁 Project Structure

```
DataSage/
├── main.py              # FastAPI application entry point
├── agent/
│   ├── __init__.py
│   ├── tools.py         # Pandas and SQL analysis tools
│   ├── memory.py        # Conversation memory management
│   ├── agent.py         # LangChain agent setup
│   └── config.py        # Agent configuration
├── data/                # Uploaded CSV files storage
├── utils/
│   ├── __init__.py
│   ├── database.py      # Database connection utilities
│   └── visualization.py # Chart generation utilities
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## 🔧 API Endpoints

- `POST /upload` - Upload CSV file for analysis
- `POST /connect` - Connect to PostgreSQL database
- `POST /ask` - Ask questions and get AI-powered insights
- `GET /health` - Health check endpoint

## 🎨 Example Response

```json
{
  "answer": "Product A had the highest revenue ($120,000) in Q4 2023, representing 35% of total quarterly sales.",
  "query_executed": "df.groupby('product')['revenue'].sum().sort_values(ascending=False).head(1)",
  "visualization": "base64_encoded_chart_image",
  "confidence": 0.95,
  "data_source": "sales.csv"
}
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details.

---

**Built with ❤️ using FastAPI, LangChain, and OpenAI**
