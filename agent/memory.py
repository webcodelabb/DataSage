"""
Conversation memory management for DATASAGE
"""
from typing import Dict, List, Optional, Any
from langchain.memory import ConversationBufferMemory
from langchain.schema import BaseMessage
import json
import os
from datetime import datetime

class ConversationMemory:
    """Manages conversation memory for different user sessions"""
    
    def __init__(self):
        self.memories: Dict[str, ConversationBufferMemory] = {}
        self.session_data: Dict[str, Dict[str, Any]] = {}
    
    def get_memory(self, session_id: str) -> ConversationBufferMemory:
        """Get or create memory for a session"""
        if session_id not in self.memories:
            self.memories[session_id] = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True,
                output_key="output"
            )
            self.session_data[session_id] = {
                "created_at": datetime.now().isoformat(),
                "last_activity": datetime.now().isoformat(),
                "message_count": 0,
                "data_sources": []
            }
        else:
            # Update last activity
            self.session_data[session_id]["last_activity"] = datetime.now().isoformat()
            self.session_data[session_id]["message_count"] += 1
        
        return self.memories[session_id]
    
    def add_message(self, session_id: str, message: str, response: str, 
                   data_source: Optional[str] = None):
        """Add a message-response pair to memory"""
        memory = self.get_memory(session_id)
        
        # Add to LangChain memory
        memory.chat_memory.add_user_message(message)
        memory.chat_memory.add_ai_message(response)
        
        # Track data sources
        if data_source and data_source not in self.session_data[session_id]["data_sources"]:
            self.session_data[session_id]["data_sources"].append(data_source)
    
    def get_chat_history(self, session_id: str) -> List[BaseMessage]:
        """Get chat history for a session"""
        memory = self.get_memory(session_id)
        return memory.chat_memory.messages
    
    def get_session_info(self, session_id: str) -> Dict[str, Any]:
        """Get session information"""
        if session_id in self.session_data:
            return self.session_data[session_id].copy()
        return {}
    
    def clear_session(self, session_id: str):
        """Clear memory for a specific session"""
        if session_id in self.memories:
            del self.memories[session_id]
        if session_id in self.session_data:
            del self.session_data[session_id]
    
    def get_all_sessions(self) -> Dict[str, Dict[str, Any]]:
        """Get information about all active sessions"""
        return self.session_data.copy()
    
    def cleanup_old_sessions(self, max_age_hours: int = 24):
        """Clean up sessions older than specified hours"""
        current_time = datetime.now()
        sessions_to_remove = []
        
        for session_id, data in self.session_data.items():
            last_activity = datetime.fromisoformat(data["last_activity"])
            age_hours = (current_time - last_activity).total_seconds() / 3600
            
            if age_hours > max_age_hours:
                sessions_to_remove.append(session_id)
        
        for session_id in sessions_to_remove:
            self.clear_session(session_id)
    
    def save_memory_to_file(self, session_id: str, filepath: str):
        """Save memory to a JSON file"""
        if session_id not in self.memories:
            return
        
        memory_data = {
            "session_id": session_id,
            "session_info": self.session_data[session_id],
            "messages": [
                {
                    "type": msg.__class__.__name__,
                    "content": msg.content
                }
                for msg in self.memories[session_id].chat_memory.messages
            ]
        }
        
        with open(filepath, 'w') as f:
            json.dump(memory_data, f, indent=2)
    
    def load_memory_from_file(self, filepath: str) -> str:
        """Load memory from a JSON file"""
        if not os.path.exists(filepath):
            return None
        
        with open(filepath, 'r') as f:
            memory_data = json.load(f)
        
        session_id = memory_data["session_id"]
        
        # Restore session data
        self.session_data[session_id] = memory_data["session_info"]
        
        # Restore messages
        memory = self.get_memory(session_id)
        for msg_data in memory_data["messages"]:
            if msg_data["type"] == "HumanMessage":
                memory.chat_memory.add_user_message(msg_data["content"])
            elif msg_data["type"] == "AIMessage":
                memory.chat_memory.add_ai_message(msg_data["content"])
        
        return session_id

# Global memory manager instance
memory_manager = ConversationMemory()
