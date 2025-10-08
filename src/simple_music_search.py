#!/usr/bin/env python3
"""
simple_music_search.py
Simple semantic search against the Chinook music vector store
"""

import time
import os
from openai import OpenAI
from dotenv import load_dotenv

# Setup
load_dotenv()
client = OpenAI()

# Your Chinook vector store ID
VECTOR_STORE_ID = os.getenv("VECTOR_STORE_ID")
if not VECTOR_STORE_ID:
    raise ValueError("VECTOR_STORE_ID environment variable is required. Please set it in your .env file.")

def search_music(query: str, model: str = "gpt-4o-mini"):
    """Search the music database using the Responses API with file_search."""
    start = time.time()
    
    try:
        response = client.responses.create(
            model=model,
            input=f"Search the music database for: {query}",
            tools=[{
                "type": "file_search",
                "vector_store_ids": [VECTOR_STORE_ID]
            }],
            instructions="""You are a music database expert with access to the Chinook music database. 
            Help users find songs, albums, and artists based on their queries. 
            Provide detailed, accurate responses with specific track names, artists, albums, and genres when possible.
            Format your responses clearly and organize results logically."""
        )
        
        duration = time.time() - start
        print(f"\n⚡ Search completed in {duration:.2f} seconds\n")
        print("🎵 MUSIC SEARCH RESULTS 🎵")
        print("═" * 60)
        print(response.output_text)
        print("═" * 60)
        
        return response.output_text
        
    except Exception as e:
        print(f"❌ Error during search: {e}")
        return None

if __name__ == "__main__":
    print("🎵 CHINOOK MUSIC DATABASE SEARCH")
    print("═" * 50)
    print("Ask questions about music in natural language!")
    print("\n💡 Example queries:")
    print("  • List albums that feature romantic songs")
    print("  • Which tracks are about the ocean or sailing")
    print("  • Show tracks with strong blues influence")
    print("  • Find rock songs from the 1980s")
    print("  • What jazz albums are available?")
    print("  • Show me classical music pieces")
    print("  • Find songs about love or relationships")
    print("  • Which artists have multiple albums?")
    print("\nType 'quit' to exit\n")

    while True:
        query = input("🎼 Your music question: ").strip()
        
        if not query or query.lower() in {"quit", "exit", "q"}:
            print("\n🎵 Thanks for exploring the music database! Goodbye! 🎵")
            break
            
        if len(query) < 3:
            print("❓ Please enter a more detailed question.")
            continue
            
        try:
            search_music(query)
            print("\n" + "─" * 50 + "\n")
        except KeyboardInterrupt:
            print("\n\n🎵 Search interrupted. Goodbye! 🎵")
            break
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            print("Please try again with a different question.\n")