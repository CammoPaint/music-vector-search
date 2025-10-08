#!/usr/bin/env python3
"""
import_chinook_to_vector.py
Import Chinook music database into OpenAI vector store
"""

import os
import sqlite3
from openai import OpenAI
from dotenv import load_dotenv
from database.connection import create_connection, close_connection

# Load environment variables
load_dotenv()

def extract_track_data(conn):
    """Extract track and artist data from the database."""
    query = """
    SELECT 
        Track.Name as TrackName,
        Artist.Name as ArtistName,
        Album.Title as AlbumTitle,
        Genre.Name as GenreName,
        Track.Milliseconds,
        Track.UnitPrice
    FROM Track
    JOIN Album ON Track.AlbumId = Album.AlbumId
    JOIN Artist ON Album.ArtistId = Artist.ArtistId
    JOIN Genre ON Track.GenreId = Genre.GenreId
    ORDER BY Artist.Name, Album.Title, Track.TrackId;
    """
    
    try:
        cursor = conn.execute(query)
        tracks = []
        
        for row in cursor.fetchall():
            track_name, artist, album, genre, duration_ms, price = row
            
            # Convert milliseconds to minutes:seconds format
            minutes = duration_ms // 60000
            seconds = (duration_ms % 60000) // 1000
            duration_str = f"{minutes}:{seconds:02d}"
            
            # Create formatted text for vector embedding
            text = f"""Track: {track_name}
Artist: {artist}
Album: {album}
Genre: {genre}
Duration: {duration_str}
Price: ${price}"""
            
            tracks.append(text)
        
        print(f"SUCCESS: Extracted {len(tracks)} tracks from database")
        return tracks
        
    except sqlite3.Error as e:
        print(f"ERROR: Error querying database: {e}")
        return []

def create_vector_store(tracks):
    """Create OpenAI vector store and upload track data."""
    client = OpenAI()
    
    try:
        # Create vector store
        vs = client.vector_stores.create(name="Chinook Music Database")
        print(f"SUCCESS: Created vector store: {vs.id}")
        
        # Save tracks to temporary file
        temp_file = "chinook_tracks.txt"
        with open(temp_file, "w", encoding="utf-8") as f:
            f.write("\n\n".join(tracks))
        
        print(f"SUCCESS: Saved {len(tracks)} tracks to {temp_file}")
        
        # Upload and process file
        print("UPLOADING: Uploading to vector store...")
        with open(temp_file, "rb") as f:
            file_batch = client.vector_stores.file_batches.upload_and_poll(
                vector_store_id=vs.id,
                files=[f]
            )
        
        print(f"SUCCESS: Upload completed. Status: {file_batch.status}")
        
        # Clean up temporary file
        os.remove(temp_file)
        print(f"CLEANUP: Cleaned up {temp_file}")
        
        return vs.id
        
    except Exception as e:
        print(f"ERROR: Error creating vector store: {e}")
        return None

def main():
    """Main function to import Chinook database to vector store."""
    print("CHINOOK DATABASE TO VECTOR STORE IMPORT")
    print("=" * 50)
    
    # Connect to database
    conn = create_connection()
    if not conn:
        return
    
    try:
        # Extract data
        tracks = extract_track_data(conn)
        if not tracks:
            print("ERROR: No tracks found to import")
            return
        
        # Create vector store
        vector_store_id = create_vector_store(tracks)
        if vector_store_id:
            print(f"\nSUCCESS!")
            print(f"Vector Store ID: {vector_store_id}")
            print(f"Total tracks imported: {len(tracks)}")
            print("\nYou can now use this vector store ID in your query script.")
        
    finally:
        close_connection(conn)

if __name__ == "__main__":
    main()