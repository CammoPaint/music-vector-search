#!/usr/bin/env python3
"""
hybrid_music_search_tools.py
Hybrid conversational search: SQL database + Vector store for Chinook music database
Uses OpenAI Tool-calling approach for intelligent routing between SQL and semantic search
"""

import time
import sqlite3
import json
from openai import OpenAI
from dotenv import load_dotenv
from database_utils import (get_schema_from_db, handle_sql_query, 
                           handle_semantic_query_legacy, 
                           add_to_conversation_history, 
                           clear_conversation_history, 
                           show_conversation_summary)

# ---------------------------------------------------------------------
# 1. Setup
# ---------------------------------------------------------------------
load_dotenv()
client = OpenAI()

# ---------------------------------------------------------------------
# 2. Hybrid Search Tools Class
# ---------------------------------------------------------------------
class HybridMusicSearchTools:


    def __init__(self):
        self.conversation_history = []
        
    def search_music(self, query: str, model: str = "gpt-4o-mini"):
        """
        Route the query to SQL database or vector store based on query type.
        """
                
        start = time.time()
        
        try:
            # Determine query type and route accordingly
            query_type = self._determine_intent(query)

            print(f"🔍 Detected query type: {query_type.upper()}")
            
            if query_type == "sql":
                result = handle_sql_query(query, self.conversation_history, model)
            else:  # semantic
                result = handle_semantic_query_legacy(query, self.conversation_history, model)
            
            duration = time.time() - start
            
            # Store the conversation
            add_to_conversation_history(self.conversation_history, query, result, query_type)
            
            print(f"\n⚡ Query completed in {duration:.2f} seconds ({query_type.upper()} search)\n")
            print("🎵 MUSIC SEARCH RESULTS 🎵")
            print("═" * 60)
            print(result)
            print("═" * 60)
            
            return result
            
        except Exception as e:
            print(f"❌ Error during search: {e}")
            return None
    
    def _determine_intent(self, query: str) -> str:
        tools = [
            {
                "type": "function",
                "name": "run_sql_query",
                "description": (
                    "Use this to answer questions that need structured or numeric data "
                    "from the music database, such as counts, lists, or filters."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "question": {
                            "type": "string",
                            "description": "The user's natural language question"
                        }
                    },
                    "required": ["question"]
                }
            },
            {
                "type": "function",
                "name": "run_vector_query",
                "description": (
                    "Use this for descriptive or semantic questions about tracks, lyrics, "
                    "or mood, that require fuzzy matching or natural language similarity search."
                ),
                "parameters": {
                    "type": "object",
                    "properties": {
                        "question": {"type": "string"}
                    },
                    "required": ["question"]
                }
            }
        ]

        response = client.responses.create(
            model="gpt-4o-mini",
            input=query,
            tools=tools,
        )

        # Case 1: Model made a tool call
        if hasattr(response, "output") and response.output and response.output[0].type == "response.function_call":
            fn_name = response.output[0].function.name
            return "sql" if fn_name == "run_sql_query" else "semantic"

        # Case 2: Model just returned text (fallback)
        if response.output_text:
            lower_text = response.output_text.lower()
            if "sql" in lower_text:
                return "sql"
            elif "vector" in lower_text or "semantic" in lower_text:
                return "semantic"

        # Fallback to heuristic if still unknown
        print("⚠️ Could not determine query type from model output. Using heuristic fallback.")
        if any(k in query.lower() for k in ["how many", "list", "count", "show"]):
            return "sql"
        return "semantic"


    def clear_conversation(self):
        """Clear conversation history."""
        clear_conversation_history(self.conversation_history)
    
    def show_conversation_summary(self):
        """Show conversation summary with query types."""
        show_conversation_summary(self.conversation_history)

# ---------------------------------------------------------------------
# 3. Interactive loop
# ---------------------------------------------------------------------
if __name__ == "__main__":
    print("🎵 HYBRID CHINOOK MUSIC SEARCH")
    print("═" * 50)
    print("🤖 Intelligent routing: SQL for data queries, Vector store for semantic search!")
    print("\n💡 Example queries:")
    print("📊 SQL Queries (structured/numeric):")
    print("  • How many tracks are there in total?")
    print("  • What are the top 5 most expensive tracks?")
    print("  • List all genres and track counts")
    print("  • Show artists with more than 10 albums")
    print("\n🧠 Semantic Queries (content/mood):")
    print("  • Find songs about love and romance")
    print("  • Show tracks with blues influence")
    print("  • What songs are good for working out?")
    print("  • Find peaceful, relaxing music")
    print("\n🔧 Special commands:")
    print("  • 'clear' - Clear conversation history")
    print("  • 'history' - Show conversation summary")
    print("  • 'quit' - Exit")
    print("\nType your question below:\n")

    # Create hybrid search instance
    music_search = HybridMusicSearchTools()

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
            music_search.search_music(query)
            print("\n" + "─" * 50 + "\n")
        except KeyboardInterrupt:
            print("\n\n🎵 Search interrupted. Goodbye! 🎵")
            break
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            print("Please try again with a different question.\n")