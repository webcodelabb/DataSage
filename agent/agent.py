"""
Main LangChain agent setup for DATASAGE
"""
from typing import Dict, List, Any, Optional
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import SystemMessage, HumanMessage
from langchain.tools import BaseTool
import json
import re
from agent.config import AgentConfig
from agent.memory import memory_manager
from agent.tools import pandas_tool, sql_tool, summarizer_tool, visualization_tool

class DataSageAgent:
    """Main agent class for DATASAGE"""
    
    def __init__(self):
        """Initialize the agent with tools and LLM"""
        self.llm = ChatOpenAI(
            model=AgentConfig.OPENAI_MODEL,
            temperature=AgentConfig.TEMPERATURE,
            max_tokens=AgentConfig.MAX_TOKENS,
            openai_api_key=AgentConfig.OPENAI_API_KEY
        )
        
        self.tools = [pandas_tool, sql_tool, summarizer_tool, visualization_tool]
        self.agent_executor = None
        self._setup_agent()
    
    def _setup_agent(self):
        """Setup the agent with prompt and tools"""
        # System prompt for the agent
        system_prompt = """You are DATASAGE, an intelligent data analysis agent. Your role is to help users analyze data and provide insights.

You have access to the following tools:
1. pandas_analysis: For analyzing CSV data using pandas operations
2. sql_database: For querying PostgreSQL databases
3. data_summarizer: For converting results into natural language insights
4. visualization: For creating charts and graphs

When a user asks a question:
1. First, determine what data source they want to analyze (CSV file or database)
2. Choose the appropriate tool(s) to answer their question
3. If the question involves data analysis, use pandas_analysis or sql_database
4. Always use data_summarizer to provide natural language insights
5. If visualization would be helpful, use the visualization tool
6. Provide clear, actionable insights in natural language

Remember:
- Always check if data sources are available before analysis
- Provide context and explanations for your findings
- Suggest follow-up questions when appropriate
- Be confident but honest about limitations
- Format your responses clearly and professionally

Current conversation context is available in the chat history."""
        
        # Create the prompt template
        prompt = ChatPromptTemplate.from_messages([
            SystemMessage(content=system_prompt),
            MessagesPlaceholder(variable_name="chat_history"),
            HumanMessage(content="{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        
        # Create the agent
        agent = create_openai_functions_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        # Create the agent executor
        self.agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            max_iterations=AgentConfig.MAX_ITERATIONS,
            handle_parsing_errors=True
        )
    
    def process_question(self, question: str, session_id: str, 
                        data_source: Optional[str] = None) -> Dict[str, Any]:
        """Process a user question and return the response"""
        try:
            # Get memory for this session
            memory = memory_manager.get_memory(session_id)
            
            # Prepare the input with context
            input_data = {
                "input": question,
                "chat_history": memory.chat_memory.messages
            }
            
            # Add data source context if provided
            if data_source:
                input_data["input"] += f"\n\nData source: {data_source}"
            
            # Execute the agent
            result = self.agent_executor.invoke(input_data)
            
            # Extract the response
            response = result.get("output", "I couldn't process your question.")
            
            # Check confidence and potentially retry
            confidence = self._assess_confidence(response, question)
            
            if confidence < AgentConfig.CONFIDENCE_THRESHOLD:
                # Try to reformulate and retry
                reformulated_question = self._reformulate_question(question, response)
                if reformulated_question != question:
                    retry_result = self.agent_executor.invoke({
                        "input": reformulated_question,
                        "chat_history": memory.chat_memory.messages
                    })
                    response = retry_result.get("output", response)
                    confidence = self._assess_confidence(response, question)
            
            # Add to memory
            memory_manager.add_message(session_id, question, response, data_source)
            
            # Extract any visualizations or data from the response
            extracted_data = self._extract_data_from_response(result)
            
            return {
                "answer": response,
                "confidence": confidence,
                "data_source": data_source,
                "query_executed": extracted_data.get("query", ""),
                "visualization": extracted_data.get("visualization", ""),
                "raw_data": extracted_data.get("data", {}),
                "session_id": session_id
            }
            
        except Exception as e:
            error_response = f"I encountered an error while processing your question: {str(e)}"
            memory_manager.add_message(session_id, question, error_response, data_source)
            
            return {
                "answer": error_response,
                "confidence": 0.0,
                "data_source": data_source,
                "query_executed": "",
                "visualization": "",
                "raw_data": {},
                "session_id": session_id,
                "error": str(e)
            }
    
    def _assess_confidence(self, response: str, question: str) -> float:
        """Assess confidence in the response"""
        # Simple confidence assessment based on response characteristics
        confidence = 0.7  # Base confidence
        
        # Increase confidence for detailed responses
        if len(response) > 100:
            confidence += 0.1
        
        # Increase confidence if response contains specific data
        if re.search(r'\d+', response):
            confidence += 0.1
        
        # Decrease confidence for error messages
        if any(word in response.lower() for word in ['error', 'failed', 'could not', 'unable']):
            confidence -= 0.3
        
        # Decrease confidence for vague responses
        if any(phrase in response.lower() for phrase in ['i don\'t know', 'not sure', 'unclear']):
            confidence -= 0.2
        
        return max(0.0, min(1.0, confidence))
    
    def _reformulate_question(self, original_question: str, response: str) -> str:
        """Reformulate the question to get better results"""
        # Simple reformulation logic
        reformulation_prompt = f"""
        The user asked: "{original_question}"
        The current response was: "{response}"
        
        Please reformulate the question to be more specific and clear for data analysis.
        Focus on:
        1. What specific data they want to analyze
        2. What type of analysis they need
        3. What insights they're looking for
        
        Reformulated question:"""
        
        try:
            reformulated = self.llm.invoke(reformulation_prompt)
            return reformulated.content
        except:
            return original_question
    
    def _extract_data_from_response(self, result: Dict[str, Any]) -> Dict[str, Any]:
        """Extract data, queries, and visualizations from the agent result"""
        extracted = {
            "query": "",
            "visualization": "",
            "data": {}
        }
        
        # Look for tool outputs in the result
        if "intermediate_steps" in result:
            for step in result["intermediate_steps"]:
                tool_name = step[0].tool
                tool_output = step[1]
                
                # Try to parse tool output
                try:
                    if isinstance(tool_output, str):
                        parsed_output = json.loads(tool_output)
                    else:
                        parsed_output = tool_output
                    
                    # Extract visualization
                    if "visualization" in parsed_output:
                        extracted["visualization"] = parsed_output["visualization"]
                    
                    # Extract data
                    if "result" in parsed_output:
                        extracted["data"] = parsed_output["result"]
                    
                    # Extract query
                    if "query" in parsed_output:
                        extracted["query"] = parsed_output["query"]
                    elif tool_name == "pandas_analysis" and "operation" in parsed_output:
                        extracted["query"] = f"Pandas {parsed_output['operation']}"
                    
                except (json.JSONDecodeError, TypeError):
                    # If parsing fails, store as string
                    extracted["data"] = str(tool_output)
        
        return extracted
    
    def get_available_data_sources(self) -> List[str]:
        """Get list of available data sources"""
        import os
        
        # Get CSV files
        csv_files = []
        if os.path.exists("data"):
            for file in os.listdir("data"):
                if file.endswith('.csv'):
                    csv_files.append(file)
        
        # Get database tables if connected
        db_tables = []
        if db_manager.engine:
            try:
                tables = db_manager.inspector.get_table_names()
                db_tables = [f"db:{table}" for table in tables]
            except:
                pass
        
        return csv_files + db_tables
    
    def get_session_history(self, session_id: str) -> List[Dict[str, str]]:
        """Get conversation history for a session"""
        messages = memory_manager.get_chat_history(session_id)
        history = []
        
        for i in range(0, len(messages), 2):
            if i + 1 < len(messages):
                history.append({
                    "user": messages[i].content,
                    "assistant": messages[i + 1].content
                })
        
        return history

# Global agent instance
data_sage_agent = DataSageAgent()
