# Chinook Vector Import & Search System

This project imports data from the SQLite music database (Chinook.db) into a new vector store and provides multiple intelligent search interfaces. It combines traditional SQL database queries with semantic vector search for comprehensive music discovery.

## Project Structure

```
chinook-vector-import
├── src
│   ├── import_chinook_to_vector.py      # Main script for importing data to vector store
│   ├── simple_music_search.py           # Basic semantic search using vector store
│   ├── query_chinook_vector.py          # Conversational search with smart context detection
│   ├── hybrid_music_search.py           # Hybrid search: SQL + Vector store (rule-based routing)
│   ├── hybrid_music_search_intent.py    # 🆕 AI-powered intent routing (SQL vs Semantic)
│   ├── hybrid_music_search_tools.py     # OpenAI tool-calling approach for intelligent routing
│   ├── hybrid_music_search_agent.py     # Autonomous agent with tool selection capabilities
│   ├── database_utils.py                # 🆕 Shared utilities for all hybrid search implementations
│   ├── database
│   │   └── connection.py                # Database connection handling
│   ├── vector_store
│   │   └── client.py                    # OpenAI client setup and vector store interaction
│   └── utils
│       └── data_processor.py            # Utility functions for data processing
├── requirements.txt                     # Project dependencies
├── .env.example                         # Template for environment variables
└── README.md                            # Project documentation
```

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd chinook-vector-import
   ```

2. **Install dependencies:**
   Make sure you have Python 3 installed. Then, install the required packages using pip:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   Copy the `.env.example` file to `.env` and fill in your OpenAI API key:
   ```bash
   cp .env.example .env
   ```

4. **Database:** 
   Place your Chinook.db file in the `data/` folder, or update `DB_PATH` in `.env`

5. **Import data to vector store:**
   Execute the main script to import data into the vector store:
   ```bash
   python src/import_chinook_to_vector.py
   ```
   This will create a vector store and return a vector store ID for use in the search scripts.

## Search Interfaces

### 🚀 **Hybrid Music Search with AI Intent Detection** (Recommended)
```bash
python src/hybrid_music_search_intent.py
```

### 🛠️ **Hybrid Music Search with Tool Selection**
```bash
python src/hybrid_music_search_tools.py
```

### 🤖 **Autonomous Agent Search**
```bash
python src/hybrid_music_search_agent.py
```

### 🔄 **Hybrid Music Search** (Rule-Based)
```bash
python src/hybrid_music_search.py
```

**All hybrid search implementations share common features:**
- 🤖 **Intelligent Routing**: Different approaches to determine SQL vs semantic search
- 🔢 **SQL Database**: For structured queries (counts, statistics, filtering, rankings)
- 🧠 **Vector Store**: For semantic queries (mood, style, content-based search)
- 💬 **Conversational**: Maintains context across multiple questions
- 🔄 **Dynamic Schema**: Automatically discovers database structure
- 📊 **Query Debugging**: Shows generated SQL and result counts
- 🛠️ **Shared Utilities**: All implementations use consolidated `database_utils.py` module

**Example Queries:**
- *SQL Routing*: "How many blues albums are there?" → Generates and executes SQL
- *Semantic Routing*: "Find songs about heartbreak" → Searches vector embeddings
- *Mixed Conversation*: "Show rock albums" → "Which ones are from the 1980s?" → "Find similar romantic songs"

**How Intent Detection Works:**
The AI analyzes each query and automatically routes to the appropriate search method:
```
User: "How many albums did Miles Davis make?"
→ AI Intent: SQL (counting/structured query)
→ Generates: SELECT COUNT(*) FROM Album WHERE Artist.Name = 'Miles Davis'

User: "Find songs that sound like Hotel California"
→ AI Intent: Semantic (similarity/style query)  
→ Searches: Vector embeddings for musical similarity
```

**Routing Approaches:**

#### � **AI Intent Detection** (`hybrid_music_search_intent.py`)
- Uses GPT-4o-mini to analyze query intent and automatically route to appropriate search method
- Most intelligent and flexible approach

#### 🛠️ **Tool Selection** (`hybrid_music_search_tools.py`)  
- Uses OpenAI function calling to let the AI choose appropriate tools
- Provides structured tool selection with reasoning

#### 🤖 **Autonomous Agent** (`hybrid_music_search_agent.py`)
- Fully autonomous agent that can chain multiple tools and operations
- Most sophisticated approach with multi-step reasoning

#### 🔄 **Rule-Based** (`hybrid_music_search.py`)
- Uses keyword-based rules to route between SQL and semantic search
- Deterministic and predictable routing logic

### 💬 **Conversational Vector Search**
```bash
python src/query_chinook_vector.py
```
- Pure semantic search with smart conversation context
- Automatically detects topic changes to maintain relevant context

### 🎯 **Simple Music Search**
```bash
python src/simple_music_search.py
```
- Basic semantic search interface
- Great for single queries without conversation context

## Query Examples by Type

### 📊 SQL Database Queries (Structured/Numerical)
These automatically route to SQL database:
- "How many tracks are there in total?"
- "What are the top 5 most expensive tracks?"
- "Show artists with more than 10 albums"
- "List all genres and their track counts"
- "Find the longest tracks in the Rock genre"
- "Which albums have more than 15 tracks?"

### 🧠 Semantic Vector Queries (Content/Mood-Based)
These automatically route to vector search:
- "Find songs about love and romance"
- "Show tracks with strong blues influence"  
- "What songs are good for working out?"
- "Find peaceful, relaxing music"
- "Songs that sound similar to Hotel California"
- "Music that makes you feel nostalgic"

### 🔄 Mixed Conversations
The system maintains context across different query types:
```
1. "How many jazz albums are there?" (SQL)
2. "Which of those have romantic themes?" (Semantic, with context)
3. "Show me the track listings" (SQL, with context)
4. "Find similar albums from other genres" (Semantic)
```

## Code Architecture & Shared Utilities

### 🛠️ **Shared Module: `database_utils.py`**
To eliminate code duplication across all hybrid search implementations, common functionality has been consolidated into a shared utilities module:

**Core Functions:**
- `get_schema_from_db()` - Dynamic database schema discovery
- `handle_sql_query()` - SQL query execution and result formatting  
- `handle_semantic_query_legacy()` - Vector store semantic search
- `add_to_conversation_history()` - Conversation context management
- `clear_conversation_history()` - History clearing utilities
- `show_conversation_summary()` - Conversation display and summarization

**Benefits:**
- ✅ **DRY Principle**: No code duplication across 4 hybrid search files
- ✅ **Maintainability**: Single source of truth for core functionality
- ✅ **Consistency**: All implementations use identical underlying logic
- ✅ **Testing**: Shared functions can be tested once and used everywhere

### 🔧 Dynamic Schema Discovery
The system automatically discovers the database structure:
- Queries SQLite system tables for current schema
- Discovers foreign key relationships
- Adapts to schema changes automatically
- Provides accurate SQL generation

### 💬 Smart Conversation Management
- **Context Detection**: Automatically determines when topics change
- **Thread Management**: Keeps related questions together
- **Memory Optimization**: Includes relevant history while managing token limits

### 🎯 Intent Classification Examples
The AI intent system recognizes patterns like:
- **Counting/Statistics**: "how many", "count", "total", "average"
- **Filtering/Ranking**: "top 5", "most expensive", "longest"
- **Semantic Content**: "about", "sounds like", "mood", "feeling"
- **Similarity**: "similar to", "like", "reminds me of"

## Special Commands

All search interfaces support:
- `clear` - Clear conversation history
- `history` - Show conversation summary with query types
- `quit` - Exit the program

## Technical Architecture

```
User Input
    ↓
Multiple Routing Approaches:
┌─────────────────┬─────────────────┬─────────────────┬─────────────────┐
│   AI Intent     │  Tool Selection │ Autonomous Agent│   Rule-Based    │
│   Detection     │                 │                 │                 │
│ (GPT-4o-mini)   │ (Function Call) │ (Multi-step AI) │ (Keywords)      │
└─────────────────┴─────────────────┴─────────────────┴─────────────────┘
    ↓
Shared Utilities (database_utils.py)
    ↓
┌─────────────────┬─────────────────┐
│   SQL Route     │  Semantic Route │
│                 │                 │
│ Schema Discovery│  Vector Store   │
│ SQL Generation  │  Embedding      │
│ Query Execution │  Search         │
│ Result Formatting│  Context       │
└─────────────────┴─────────────────┘
    ↓
Formatted Response + Conversation Context
```

## Database Information

The Chinook database contains comprehensive music data including:
- **Artists**: 275 artists from various genres
- **Albums**: 347 albums with detailed metadata  
- **Tracks**: 3,503 tracks with duration, pricing, and genre information
- **Genres**: 25 different music genres
- **Customers & Sales**: Customer data and purchase history

## Contributing

Feel free to submit issues or pull requests if you have suggestions or improvements for the project.

## License

This project is open source and available under the [MIT License](LICENSE).