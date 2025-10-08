def format_artist_data(artist_id, artist_name):
    return {
        "id": artist_id,
        "name": artist_name
    }

def format_track_data(track_id, track_name, artist_id):
    return {
        "id": track_id,
        "name": track_name,
        "artist_id": artist_id
    }

def process_artist_data(artist_rows):
    return [format_artist_data(row[0], row[1]) for row in artist_rows]

def process_track_data(track_rows):
    return [format_track_data(row[0], row[1], row[2]) for row in track_rows]