# 🚀 DATASAGE Quick Start Guide

Get up and running with DATASAGE in 5 minutes!

## Prerequisites

- Python 3.8 or higher
- OpenAI API key (get one at https://platform.openai.com/)

## Quick Setup

1. **Clone and setup**:
```bash
cd DataSage
python setup.py
```

2. **Configure your API key**:
```bash
# Edit .env file and add your OpenAI API key
nano .env
```

3. **Start the server**:
```bash
uvicorn main:app --reload
```

4. **Test the system**:
```bash
python test_datasage.py
```

5. **Open the web interface**:
   - Open `frontend.html` in your browser
   - Or visit `http://localhost:8000/docs` for API documentation

## Example Usage

### 1. Upload Data
- Use the web interface or API to upload a CSV file
- Sample data is included: `data/sample_sales.csv`

### 2. Ask Questions
```bash
curl -X POST "http://localhost:8000/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "Which product had the highest revenue?",
    "session_id": "user123",
    "data_source": "sample_sales.csv"
  }'
```

### 3. Connect to Database
```bash
curl -X POST "http://localhost:8000/connect" \
  -H "Content-Type: application/json" \
  -d '{
    "host": "localhost",
    "port": 5432,
    "database": "your_db",
    "username": "user",
    "password": "password"
  }'
```

## Key Features

- 🤖 **AI-Powered Analysis**: Ask questions in natural language
- 📊 **Automatic Visualizations**: Charts generated automatically
- 💾 **Multiple Data Sources**: CSV files and PostgreSQL databases
- 🧠 **Conversation Memory**: Agent remembers your previous questions
- 🔄 **Confidence Handling**: Automatic query reformulation for better results

## API Endpoints

- `POST /upload` - Upload CSV files
- `POST /connect` - Connect to PostgreSQL database
- `POST /ask` - Ask questions and get insights
- `GET /data-sources` - List available data sources
- `GET /session/{id}/history` - Get conversation history
- `POST /visualize` - Create custom visualizations

## Troubleshooting

### Common Issues

1. **"OpenAI API key not found"**
   - Make sure you've added your API key to the `.env` file

2. **"Module not found" errors**
   - Run `pip install -r requirements.txt`

3. **Server won't start**
   - Check if port 8000 is available
   - Try `uvicorn main:app --reload --port 8001`

4. **Database connection fails**
   - Verify your PostgreSQL credentials
   - Ensure the database server is running

### Getting Help

- Check the full README.md for detailed documentation
- Review the API documentation at `http://localhost:8000/docs`
- Run the test suite: `python test_datasage.py`

## Next Steps

- Explore the sample data with different questions
- Upload your own CSV files
- Connect to your PostgreSQL database
- Build a custom frontend using the API
- Extend the agent with custom tools

---

**Happy analyzing! 🧠📊**
