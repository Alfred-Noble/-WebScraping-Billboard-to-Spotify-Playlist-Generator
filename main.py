import requests
import spotipy
from bs4 import BeautifulSoup
from spotipy.oauth2 import SpotifyOAuth
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

# date_user = input("Which year do you want to travel to? Type the date in this format YYYY-MM-DD")
header = {"USER-AGENT":	"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"}
url = "https://www.billboard.com/charts/hot-100/"
scope = "playlist-modify-private"
response = requests.get(url=url,headers=header)
response_data = response.text
year = datetime.now().year
soup = BeautifulSoup(response_data,"html.parser")
song_banner = soup.select("li.o-chart-results-list__item > h3")
sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
    client_id=os.getenv("SPOTIFY_ID"),
    client_secret=os.getenv("SPOTIFY_SECRET"),
    redirect_uri=os.getenv("SPOTIFY_URI"),
    scope="playlist-modify-private"
))
user_id = sp.current_user()["id"]
print(f"Your Spotify User ID is: {user_id}")
playlist= sp.user_playlist_create(user=user_id,name="2025-08-08",public=False,description="Music Playlist for 8th August 2025 from BillBoard")
playlist_id = playlist["id"]
song_uris = []
for h3 in song_banner:
    title = h3.getText().strip()
    parent = h3.find_parent("li")
    artist_tag = parent.select_one("span.c-label")
    artist = artist_tag.getText().strip() if artist_tag else "Unknown"
    query = f"track: {title} year:{year}"
    try:
        result_dict = sp.search(q=query, type="track")
        uri = result_dict["tracks"]["items"][0]["uri"]
        print(uri)
        song_uris.append(uri)
        print(f"✅ Found: {title} - {artist}")
    except IndexError:
        print(f"SKipping: {title} (not found)")

sp.user_playlist_add_tracks(user=user_id,playlist_id=playlist_id,tracks=song_uris)

print(f"\n🎉 Playlist created successfully with {len(song_uris)} tracks!")

playlist_url = playlist["external_urls"]["spotify"]
print(f"🎧 Your playlist is live at: {playlist_url}")
