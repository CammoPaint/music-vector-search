#!/usr/bin/env python3
"""
query_chinook_vector.py
Conversational semantic search against the Chinook music vector store
"""

import time
import os
from openai import OpenAI
from dotenv import load_dotenv

# ---------------------------------------------------------------------
# 1. Setup
# ---------------------------------------------------------------------
load_dotenv()  # loads OPENAI_API_KEY from .env

client = OpenAI()

# Your Chinook vector store ID
VECTOR_STORE_ID = os.getenv("VECTOR_STORE_ID")
if not VECTOR_STORE_ID:
    raise ValueError("VECTOR_STORE_ID environment variable is required. Please set it in your .env file.")

# ---------------------------------------------------------------------
# 2. Conversational search class
# ---------------------------------------------------------------------
class ConversationalMusicSearch:
    def __init__(self):
        self.conversation_history = []
        
    def search_music_collection(self, query: str, model: str = "gpt-4o-mini"):
        """
        Run a semantic search query against the Chinook music vector store with conversation context.
        """
        start = time.time()
        
        try:
            # Build conversation context
            context = self._build_conversation_context(query)
            
            response = client.responses.create(
                model=model,
                input=context,
                tools=[{
                    "type": "file_search",
                    "vector_store_ids": [VECTOR_STORE_ID]
                }],
                instructions="""You are a music database expert with access to the Chinook music database. 
                Help users find songs, albums, and artists based on their queries. 
                Maintain conversation context and refer to previous responses when relevant.
                Provide detailed, accurate responses with specific track names, artists, albums, and genres when possible.
                Format your responses clearly and organize results logically.
                When users ask follow-up questions, reference your previous responses appropriately."""
            )
            
            duration = time.time() - start
            
            # Store the conversation
            self.conversation_history.append({
                "query": query,
                "response": response.output_text,
                "timestamp": time.time()
            })
            
            print(f"\n⚡ Query completed in {duration:.2f} seconds\n")
            print("🎵 MUSIC SEARCH RESULTS 🎵")
            print("═" * 60)
            print(response.output_text)
            print("═" * 60)
            
            return response.output_text
                
        except Exception as e:
            print(f"❌ Error during search: {e}")
            return None
    
    def _build_conversation_context(self, current_query: str) -> str:
        """Build conversation context including previous Q&A pairs."""
        if not self.conversation_history:
            return f"""Search the music database for: {current_query}
            
Please provide detailed results including:
- Track names
- Artist names  
- Album titles
- Genres
- Any other relevant details

Format the results in a clear, organized way."""
        
        # Include recent conversation history (last 2 exchanges with full detail)
        context_parts = ["Previous conversation context:"]
        recent_history = self.conversation_history[-2:]  # Last 2 exchanges with full detail
        
        for i, exchange in enumerate(recent_history, 1):
            context_parts.append(f"\nQ{i}: {exchange['query']}")
            # Include the full response without truncation
            context_parts.append(f"A{i}: {exchange['response']}")
        
        context_parts.append(f"\nCurrent question: {current_query}")
        context_parts.append("""
Please provide detailed results including:
- Track names
- Artist names  
- Album titles
- Genres
- Any other relevant details

IMPORTANT: When answering follow-up questions, carefully reference the previous responses above. 
If the user asks about "these" or "those", they are referring to items from the previous answers.
Format the results in a clear, organized way.""")
        
        return "\n".join(context_parts)
    
    def clear_conversation(self):
        """Clear conversation history to start fresh."""
        self.conversation_history = []
        print("🧹 Conversation history cleared. Starting fresh!")
    
    def show_conversation_summary(self):
        """Show a summary of the current conversation."""
        if not self.conversation_history:
            print("📝 No conversation history yet.")
            return
        
        print(f"\n📝 CONVERSATION SUMMARY ({len(self.conversation_history)} exchanges)")
        print("─" * 50)
        for i, exchange in enumerate(self.conversation_history, 1):
            print(f"{i}. {exchange['query']}")
        print("─" * 50)

# ---------------------------------------------------------------------
# 3. Interactive loop
# ---------------------------------------------------------------------
if __name__ == "__main__":
    print("🎵 CHINOOK MUSIC DATABASE SEARCH (Conversational)")
    print("═" * 50)
    print("Ask questions about music in natural language!")
    print("� This version remembers your conversation for follow-up questions!")
    print("\n💡 Example conversation:")
    print("  1. 'Show me rock albums'")
    print("  2. 'Which of those are from the 1980s?'")
    print("  3. 'What about jazz albums from that decade?'")
    print("\n🔧 Special commands:")
    print("  • 'clear' - Clear conversation history")
    print("  • 'history' - Show conversation summary")
    print("  • 'quit' - Exit")
    print("\nType your question below:\n")

    # Create conversational search instance
    music_search = ConversationalMusicSearch()

    while True:
        query = input("🎼 Your music question: ").strip()
        
        if not query or query.lower() in {"quit", "exit", "q"}:
            print("\n🎵 Thanks for exploring the music database! Goodbye! 🎵")
            break
            
        if query.lower() == "clear":
            music_search.clear_conversation()
            continue
            
        if query.lower() in {"history", "summary"}:
            music_search.show_conversation_summary()
            continue
            
        if len(query) < 3:
            print("❓ Please enter a more detailed question.")
            continue
            
        try:
            music_search.search_music_collection(query)
            print("\n" + "─" * 50 + "\n")
        except KeyboardInterrupt:
            print("\n\n🎵 Search interrupted. Goodbye! 🎵")
            break
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            print("Please try again with a different question.\n")