#!/usr/bin/env python3
"""
hybrid_music_search_tools.py
Hybrid conversational search: SQL database + Vector store for Chinook music database
Uses OpenAI Tool-calling approach to select the appropriate tools to use for each query
"""

import time
import sqlite3
import json
from openai import OpenAI
from dotenv import load_dotenv
from database_utils import (
    get_schema_from_db, 
    handle_sql_query,
    handle_semantic_query_legacy,
    add_to_conversation_history,
    clear_conversation_history,
    show_conversation_summary
)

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
            # run the agentic query
            result = self._run_agentic_query(query)
            
            duration = time.time() - start
            
            # Store the conversation
            add_to_conversation_history(self.conversation_history, query, result, "agentic")
            
            print(f"\n⚡ Query completed in {duration:.2f} seconds\n")
            print("🎵 MUSIC SEARCH RESULTS 🎵")
            print("═" * 60)
            print(result)
            print("═" * 60)
            
            return result
            
        except Exception as e:
            print(f"❌ Error during search: {e}")
            return None
    
    def _run_agentic_query(self, query: str, model: str = "gpt-4o-mini"):
        """
        Runs the query through an autonomous agent that can choose from available tools
        (SQL or semantic search) or answer directly. Designed to scale to more tools later.
        """

        # --- Step 1: Define available tools ---
        tools = [
            {
                "type": "function",
                "function": {
                    "name": "run_sql_query",
                    "description": (
                        "Use this to answer structured or numeric questions about the Chinook "
                        "music database — for example, counts, lists, comparisons, or filters "
                        "(like 'How many albums did Miles Davis make?' or 'List all rock genres')."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "question": {"type": "string", "description": "The user's question."}
                        },
                        "required": ["question"],
                    },
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "run_semantic_search",
                    "description": (
                        "Use this to answer descriptive, thematic, or fuzzy questions about songs, "
                        "artists, or moods — for example, 'Find relaxing tracks', "
                        "'Songs about love', or 'Show music similar to Hotel California'."
                    ),
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "question": {"type": "string", "description": "The user's question."}
                        },
                        "required": ["question"],
                    },
                }
            },
        ]

        # --- Step 2: Define the agent's reasoning instructions ---
        system_instructions = (
            "You are a strict reasoning agent that must choose the correct tool to answer questions "
            "about the music database. You **must** call a tool when the question involves data, facts, "
            "counts, albums, artists, genres, tracks, or queries that can be answered from structured "
            "music data. Use `run_sql_query` for factual, numeric, or database-type queries. "
            "Use `run_semantic_search` for descriptive or fuzzy questions (moods, themes, meanings). "
            "Only answer directly in plain text if the question is purely general or conceptual and "
            "cannot be answered from the database or vector store."
        )

        # --- Step 3: Ask the model to decide and optionally call a tool ---
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_instructions},
                {"role": "user", "content": query},
            ],
            tools=tools,
            tool_choice="auto"
        )

        # --- Step 4: Handle tool invocation ---
        if response.choices[0].message.tool_calls:
            tool_call = response.choices[0].message.tool_calls[0]
            fn_name = tool_call.function.name
            args = json.loads(tool_call.function.arguments) if tool_call.function.arguments else {}

            tool_registry = {
                "run_sql_query": lambda query, model: handle_sql_query(query, self.conversation_history, model),
                "run_semantic_search": lambda query, model: handle_semantic_query_legacy(query, model, self.conversation_history),
            }

            handler = tool_registry.get(fn_name)
            if handler:
                print(f"🧠 Agent chose tool: {fn_name}")
                return handler(args.get("question", query), model)
            else:
                print(f"⚠️ No handler found for tool '{fn_name}'. Returning LLM text.")
                return response.choices[0].message.content or ""

        # --- Step 5: No tool was used — just text response ---
        print("💬 Agent decided no tool was needed (plain text answer).")
        return response.choices[0].message.content or ""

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