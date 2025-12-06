"""
Chat History Manager
Handles persistence of conversations to disk with save, load, list, and delete operations
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional


class ChatHistoryManager:
    """Manages persistent chat conversation storage"""
    
    def __init__(self, history_dir: str = "data/chat_history"):
        """Initialize chat history manager
        
        Args:
            history_dir: Directory to store chat history files
        """
        self.history_dir = Path(history_dir)
        self.history_dir.mkdir(parents=True, exist_ok=True)
    
    def save_conversation(self, conversation_id: str, messages: List[Dict], 
                         profile: Dict, title: Optional[str] = None) -> str:
        """Save a conversation to disk
        
        Args:
            conversation_id: Unique identifier for conversation
            messages: List of message dicts with 'role' and 'content'
            profile: User profile dict
            title: Optional conversation title (auto-generated if not provided)
        
        Returns:
            Path to saved conversation file
        """
        # Generate title from first user message if not provided
        if not title:
            for msg in messages:
                if msg.get('role') == 'user':
                    title = msg['content'][:50]  # First 50 chars
                    break
            if not title:
                title = "Untitled Conversation"
        
        conversation_data = {
            "id": conversation_id,
            "title": title,
            "created_at": datetime.now().isoformat(),
            "messages": messages,
            "profile": profile,
            "message_count": len([m for m in messages if m.get('role') == 'user'])
        }
        
        # Save to JSON file
        file_path = self.history_dir / f"{conversation_id}.json"
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(conversation_data, f, indent=2, ensure_ascii=False)
        
        return str(file_path)
    
    def load_conversation(self, conversation_id: str) -> Optional[Dict]:
        """Load a conversation from disk
        
        Args:
            conversation_id: ID of conversation to load
        
        Returns:
            Conversation dict with messages and profile, or None if not found
        """
        file_path = self.history_dir / f"{conversation_id}.json"
        
        if not file_path.exists():
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError:
            return None
    
    def list_conversations(self, limit: int = 50) -> List[Dict]:
        """List all saved conversations (most recent first)
        
        Args:
            limit: Maximum number of conversations to return
        
        Returns:
            List of conversation metadata dicts
        """
        conversations = []
        
        # Find all JSON files in history directory
        json_files = sorted(
            self.history_dir.glob('*.json'),
            key=lambda x: x.stat().st_mtime,
            reverse=True  # Most recent first
        )
        
        for file_path in json_files[:limit]:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    conversations.append({
                        "id": data.get('id'),
                        "title": data.get('title', 'Untitled'),
                        "created_at": data.get('created_at'),
                        "message_count": data.get('message_count', 0)
                    })
            except json.JSONDecodeError:
                continue
        
        return conversations
    
    def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation
        
        Args:
            conversation_id: ID of conversation to delete
        
        Returns:
            True if deleted successfully, False otherwise
        """
        file_path = self.history_dir / f"{conversation_id}.json"
        
        if not file_path.exists():
            return False
        
        try:
            file_path.unlink()  # Delete the file
            return True
        except Exception:
            return False
    
    def get_conversation_stats(self) -> Dict:
        """Get statistics about saved conversations
        
        Returns:
            Dict with total conversations, total messages, storage size
        """
        total_conversations = 0
        total_messages = 0
        total_size_bytes = 0
        
        for file_path in self.history_dir.glob('*.json'):
            try:
                total_conversations += 1
                total_size_bytes += file_path.stat().st_size
                
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    total_messages += len(data.get('messages', []))
            except (json.JSONDecodeError, OSError):
                continue
        
        return {
            "total_conversations": total_conversations,
            "total_messages": total_messages,
            "total_size_mb": total_size_bytes / (1024 * 1024)
        }
