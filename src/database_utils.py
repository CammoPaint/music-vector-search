#!/usr/bin/env python3
"""
database_utils.py
Shared database utilities for the Chinook music database hybrid search system.
"""

import sqlite3
import json
import time
import os
from openai import OpenAI
from dotenv import load_dotenv
from database.connection import create_connection, close_connection

# Load environment and initialize OpenAI client
load_dotenv()
client = OpenAI()

# Configuration
VECTOR_STORE_ID = os.getenv("VECTOR_STORE_ID")
if not VECTOR_STORE_ID:
    raise ValueError("VECTOR_STORE_ID environment variable is required. Please set it in your .env file.")

# Global schema cache to avoid repeated queries across all modules
_schema_cache = None

def get_schema_from_db():
    """
    Dynamically query the database schema with global caching.
    """
    global _schema_cache
    
    if _schema_cache:
        return _schema_cache
    
    try:
        conn = create_connection()
        if not conn:
            return "❌ Failed to connect to database"
            
        cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [t[0] for t in cursor.fetchall()]
        
        schema_parts = ["Database Schema (Chinook Music Database):\n"]
        
        for table in tables:
            # Get column information
            cols = conn.execute(f"PRAGMA table_info({table})").fetchall()
            column_details = []
            
            for col in cols:
                col_name = col[1]
                col_type = col[2]
                is_pk = col[5] == 1
                not_null = col[3] == 1
                
                detail = col_name
                if is_pk:
                    detail += " (Primary Key)"
                elif not_null:
                    detail += " (NOT NULL)"
                
                column_details.append(detail)
            
            schema_parts.append(f"{table}: {column_details}")
            
            # Get foreign key information
            fks = conn.execute(f"PRAGMA foreign_key_list({table})").fetchall()
            if fks:
                fk_details = []
                for fk in fks:
                    fk_details.append(f"{fk[3]} -> {fk[2]}.{fk[4]}")
                schema_parts.append(f"  Foreign Keys: {fk_details}")
            
            schema_parts.append("")  # Empty line between tables
        
        # Add relationship information based on common patterns
        schema_parts.extend([
            "Common Relationships:",
            "- Artist -> Album (one-to-many via ArtistId)",
            "- Album -> Track (one-to-many via AlbumId)", 
            "- Genre -> Track (one-to-many via GenreId)",
            "- MediaType -> Track (one-to-many via MediaTypeId)",
            "- Customer -> Invoice (one-to-many via CustomerId)",
            "- Invoice -> InvoiceLine (one-to-many via InvoiceId)",
            "- Track -> InvoiceLine (one-to-many via TrackId)",
            "",
            "Important Notes:",
            "- GenreId is ONLY on Track table, NOT on Album table",
            "- To find albums by genre, JOIN through Track table",
            "- Milliseconds field contains duration in milliseconds",
            "- UnitPrice field contains track prices",
            "- Use DISTINCT when counting albums to avoid duplicates from multiple tracks"
        ])
        
        close_connection(conn)
        
        _schema_cache = "\n".join(schema_parts)
        return _schema_cache
        
    except Exception as e:
        print(f"❌ Error getting schema: {e}")
        # Fallback to basic schema if dynamic query fails
        fallback_schema = """
        Database Schema (Chinook Music Database):
        
        Basic Tables:
        - Track (TrackId, Name, AlbumId, MediaTypeId, GenreId, Composer, Milliseconds, Bytes, UnitPrice)
        - Album (AlbumId, Title, ArtistId)
        - Artist (ArtistId, Name)
        - Genre (GenreId, Name)
        - MediaType (MediaTypeId, Name)
        """
        _schema_cache = fallback_schema
        return _schema_cache

def clear_schema_cache():
    """
    Clear the schema cache to force a fresh database query on next access.
    """
    global _schema_cache
    _schema_cache = None
    print("INFO: Database schema cache cleared.")

# ---------------------------------------------------------------------
# SQL Query Handling Functions
# ---------------------------------------------------------------------

def handle_sql_query(query: str, conversation_history: list = None, model: str = "gpt-4o-mini") -> str:
    """
    Handle structured queries using SQL database.
    """
    try:
        # Generate SQL query using LLM
        sql_query = generate_sql_query(query, conversation_history, model)
        
        if not sql_query:
            return "❌ Could not generate SQL query for this request."
        
        # Show the generated SQL for debugging
        print(f"🔍 Generated SQL: {sql_query}")
        
        # Execute SQL query
        results = execute_sql_query(sql_query)
        
        if results is None:
            return f"❌ Error executing SQL query: {sql_query}"
        
        # Show result count for debugging
        print(f"📊 Found {results['count']} results")
        
        # Format results using LLM
        formatted_result = format_sql_results(query, sql_query, results, model)
        return formatted_result
        
    except Exception as e:
        return f"❌ Error in SQL query handling: {e}"

def generate_sql_query(query: str, conversation_history: list = None, model: str = "gpt-4o-mini") -> str:
    """
    Generate SQL query based on natural language query using dynamic schema.
    """
    # Get fresh schema from database
    schema_info = get_schema_from_db()
    
    context = build_conversation_context_for_sql(query, conversation_history)
    
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": f"""You are a SQL expert for the Chinook music database. 
                Generate ONLY the SQL query without any explanation or formatting.
                Return only the SQL statement that can be executed directly.
                
                {schema_info}
                
                CRITICAL: Table names are CASE-SENSITIVE and use PascalCase:

                Important SQL Rules:
                - Use exact table names as shown above (PascalCase)
                - Use proper JOINs between tables based on foreign key relationships
                - For duration queries, Milliseconds field contains duration in milliseconds
                - For price queries, use UnitPrice field
                - Always include relevant fields in SELECT
                - Use LIMIT only when specifically asked for "top N" queries
                - For "more than X" queries, use HAVING clause with COUNT
                - Do NOT add LIMIT unless explicitly requested
                - Show ALL results that match the criteria
                - When querying albums by genre, remember GenreId is on Track table, so JOIN through Track
                - Use DISTINCT when counting albums to avoid duplicates from multiple tracks per album
                
                Example correct query: SELECT COUNT(*) FROM Track JOIN Genre ON Track.GenreId = Genre.GenreId WHERE Genre.Name = 'Jazz';"""
            },
            {
                "role": "user",
                "content": context
            }
        ],
        temperature=0.1
    )
    
    sql_query = response.choices[0].message.content.strip()
    
    # Clean up the SQL query (remove markdown formatting if present)
    if sql_query.startswith("```sql"):
        sql_query = sql_query[6:]
    if sql_query.endswith("```"):
        sql_query = sql_query[:-3]
    
    return sql_query.strip()

def execute_sql_query(sql_query: str):
    """
    Execute SQL query against the Chinook database.
    """
    try:
        conn = create_connection()
        if not conn:
            return [], []
            
        cursor = conn.execute(sql_query)
        
        # Get column names
        columns = [description[0] for description in cursor.description]
        
        # Fetch results
        rows = cursor.fetchall()
        
        close_connection(conn)
        
        # Convert to list of dictionaries
        results = []
        for row in rows:
            results.append(dict(zip(columns, row)))
        
        return {
            "columns": columns,
            "rows": results,
            "count": len(results)
        }
        
    except Exception as e:
        print(f"SQL Error: {e}")
        return None

def format_sql_results(original_query: str, sql_query: str, results: dict, model: str = "gpt-4o-mini") -> str:
    """
    Format SQL results into a human-readable response.
    """
    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": """You are a music database expert. Format the SQL query results into a clear, 
                human-readable response that directly answers the user's question.
                
                Guidelines:
                - Be concise but informative
                - Use bullet points or numbered lists for multiple results
                - Include relevant details like artist names, track counts, durations, prices
                - If the results are empty, say so clearly
                - Format numbers appropriately (durations as MM:SS, prices with $)"""
            },
            {
                "role": "user",
                "content": f"""Original question: {original_query}
                
SQL query executed: {sql_query}

Results ({results['count']} rows):
{json.dumps(results['rows'], indent=2)}

Please format this into a clear answer to the original question."""
            }
        ],
        temperature=0.3
    )
    
    return response.choices[0].message.content

def build_conversation_context_for_sql(current_query: str, conversation_history: list = None) -> str:
    """Build conversation context for SQL queries."""
    if not conversation_history:
        return f"Generate SQL for: {current_query}"
    
    context_parts = ["Previous conversation context:"]
    recent_history = conversation_history[-2:]
    
    for i, exchange in enumerate(recent_history, 1):
        context_parts.append(f"\nQ{i}: {exchange['query']} (Type: {exchange['query_type'].upper()})")
        # Include response summary for context
        response_summary = exchange['response'][:300] + "..." if len(exchange['response']) > 300 else exchange['response']
        context_parts.append(f"A{i}: {response_summary}")
    
    context_parts.append(f"\nCurrent SQL request: {current_query}")
    return "\n".join(context_parts)

# ---------------------------------------------------------------------
# Semantic Search and Conversation Utilities
# ---------------------------------------------------------------------

def handle_semantic_query(query: str, conversation_history: list = None, model: str = "gpt-4o-mini") -> str:
    """
    Handle semantic queries using vector store.
    """
    try:
        context = build_conversation_context_for_semantic(query, conversation_history)
        
        # Use the correct OpenAI API for vector store search
        response = client.beta.threads.create()
        thread_id = response.id
        
        # Add message to thread
        client.beta.threads.messages.create(
            thread_id=thread_id,
            role="user",
            content=context
        )
        
        # Create and run assistant with vector store
        assistant = client.beta.assistants.create(
            model=model,
            instructions="""You are a music database expert with access to the Chinook music database. 
            Help users find songs, albums, and artists based on semantic queries about music content, mood, or style.
            Provide detailed, accurate responses with specific track names, artists, albums, and genres when possible.
            Format your responses clearly and organize results logically.
            When users ask follow-up questions, reference your previous responses appropriately.""",
            tools=[{
                "type": "file_search"
            }],
            tool_resources={
                "file_search": {
                    "vector_store_ids": [VECTOR_STORE_ID]
                }
            }
        )
        
        # Run the assistant
        run = client.beta.threads.runs.create(
            thread_id=thread_id,
            assistant_id=assistant.id
        )
        
        # Wait for completion
        import time
        while run.status in ['queued', 'in_progress']:
            time.sleep(0.5)
            run = client.beta.threads.runs.retrieve(thread_id=thread_id, run_id=run.id)
        
        if run.status == 'completed':
            # Get the assistant's response
            messages = client.beta.threads.messages.list(thread_id=thread_id)
            return messages.data[0].content[0].text.value
        else:
            return f"❌ Error in semantic search: Run status {run.status}"
        
    except Exception as e:
        return f"❌ Error in semantic search: {e}"

def handle_semantic_query_legacy(query: str, conversation_history: list = None, model: str = "gpt-4o-mini") -> str:
    """
    Handle semantic queries using legacy responses API (for backward compatibility).
    """
    try:
        context = build_conversation_context_for_semantic(query, conversation_history)
        
        response = client.responses.create(
            model=model,
            input=context,
            tools=[{
                "type": "file_search",
                "vector_store_ids": [VECTOR_STORE_ID]
            }],
            instructions="""You are a music database expert with access to the Chinook music database. 
            Help users find songs, albums, and artists based on semantic queries about music content, mood, or style.
            Provide detailed, accurate responses with specific track names, artists, albums, and genres when possible.
            Format your responses clearly and organize results logically.
            When users ask follow-up questions, reference your previous responses appropriately."""
        )
        
        return response.output_text
        
    except Exception as e:
        return f"❌ Error in semantic search: {e}"

def build_conversation_context_for_semantic(current_query: str, conversation_history: list = None) -> str:
    """Build conversation context for semantic queries."""
    if not conversation_history:
        return f"""Search the music database for: {current_query}
        
Please provide detailed results including:
- Track names
- Artist names  
- Album titles
- Genres
- Any other relevant details

Format the results in a clear, organized way."""
    
    context_parts = ["Previous conversation context:"]
    recent_history = conversation_history[-2:]
    
    for i, exchange in enumerate(recent_history, 1):
        context_parts.append(f"\nQ{i}: {exchange['query']} (Type: {exchange['query_type'].upper()})")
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
Format the results in a clear, organized way.""")
    
    return "\n".join(context_parts)

# ---------------------------------------------------------------------
# Conversation Management Utilities
# ---------------------------------------------------------------------

def clear_conversation_history(conversation_history: list) -> None:
    """Clear conversation history."""
    conversation_history.clear()
    print("🧹 Conversation history cleared. Starting fresh!")

def show_conversation_summary(conversation_history: list) -> None:
    """Show conversation summary with query types."""
    if not conversation_history:
        print("📝 No conversation history yet.")
        return
    
    print(f"\n📝 CONVERSATION SUMMARY ({len(conversation_history)} exchanges)")
    print("─" * 60)
    for i, exchange in enumerate(conversation_history, 1):
        query_type_icon = "🔢" if exchange['query_type'] == 'sql' else "🧠"
        print(f"{i}. {query_type_icon} [{exchange['query_type'].upper()}] {exchange['query']}")
    print("─" * 60)

def add_to_conversation_history(conversation_history: list, query: str, response: str, query_type: str) -> None:
    """Add an exchange to conversation history."""
    conversation_history.append({
        "query": query,
        "response": response,
        "query_type": query_type,
        "timestamp": time.time()
    })