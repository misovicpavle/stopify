import os
import time
from dotenv import load_dotenv
import requests
import io
from minio import Minio


load_dotenv()
JAMENDO_CLIENT_ID = os.getenv("JAMENDO_CLIENT_ID")
JAMENDO_LIMIT = int(os.getenv("JAMENDO_LIMIT", 200))
url = "https://api.jamendo.com/v3.0/tracks/"

TOTAL_SONGS = 5  # how many songs do you want to download?
RATE_LIMIT_DELAY = 0.5  # wait half a second between downloads so you dont get blocked

batch_size = min(TOTAL_SONGS, JAMENDO_LIMIT)
parameters = {
    "client_id": JAMENDO_CLIENT_ID,
    "format": "json",
    "limit": batch_size,
    "include": "musicinfo",
    "audiodlformat": "mp32"
}

os.makedirs("test_mp3s", exist_ok=True)
song_count = 0
offset = 0


#MinIO bucket definition
minio_client = Minio("localhost:9000")  # ?
if not minio_client.bucket_exists("tracks"):
    minio_client.make_bucket("tracks")

while song_count < TOTAL_SONGS:  # go through batches of up to 200 songs each
    parameters["offset"] = offset  # how many tracks to skip from the start
    answer = requests.get(url, params=parameters, timeout=15)  # response stored
    answer.raise_for_status()  # prevents writing eg. "429 Too many requests" as raw text
    data = answer.json()

    if not data["results"]:  # stop if Jamendo runs out of tracks
        break

    for song in data["results"]:  # look through batch records
        if not song["audiodownload_allowed"]:
            continue

        file_path = f"test_mp3s/{song['id']}.mp3"  # how we'll name downloads
        if os.path.exists(file_path):  # skip before downloading audio if already saved
            continue

        try:
            mp3_url = song["audiodownload"]
            audio_response = requests.get(mp3_url, timeout=15)  # fetch from download field
            audio_response.raise_for_status()

            # create minio bucket object
            # wrap the data
            data = io.BytesIO(audio_response.content)
            minio_client.put_object("tracks", f"{song['id']}.mp3", data, len(audio_response.content))

            # --- LATER: replace these prints with a PostgreSQL SQLAlchemy insert ---
            genres = song.get("musicinfo", {}).get("tags", {}).get("genres", [])
            print(f"Saved [{song_count + 1}/{TOTAL_SONGS}]: {song['name']} - {song['artist_name']} | {genres} | {song['duration']}s")

            song_count += 1
            time.sleep(RATE_LIMIT_DELAY)

            if song_count >= TOTAL_SONGS:
                break
        except Exception as e:
            print(f"Failed to download {song['id']}: {e}")

    offset += batch_size
    time.sleep(RATE_LIMIT_DELAY)