from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from yandex_music import Client
import os
import httpx
from sort_genres import sort_waves_by_genre

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Токен только из переменной окружения (не храним его в коде).
TOKEN = os.environ["YM_TOKEN"]
client = Client(TOKEN).init()









def _first_track(query: str):
    result = client.search(query)
    if not result.tracks or not result.tracks.results:
        return None
    return result.tracks.results[0]





@app.get("/search")
def search_track(query: str):
    try:
        track = _first_track(query)
        if track is None:
            return {"error": "Ничего не найдено"}

        download_info = track.get_download_info(get_direct_links=True)
        direct_url = download_info[0].direct_link
        tag = _tag(_track_genre(track))

        return {
            "title": track.title,
            "artist": track.artists[0].name,
            "url": direct_url,
            "genre": tag["id"],
            "genre_label": tag["label"],
        }
    except Exception as e:
        return {"error": str(e)}


@app.get("/stream")
async def stream_track(url: str):
    try:
        async with httpx.AsyncClient() as client_http:
            req = await client_http.get(url, follow_redirects=True)
            req.raise_for_status()

            headers = {
                "Content-Type": "audio/mpeg",
                "Content-Length": str(len(req.content)),
                "Accept-Ranges": "bytes",
            }
            return Response(content=req.content, headers=headers, media_type="audio/mpeg")
    except Exception as e:
        return Response(content=f"Error: {str(e)}", status_code=500)
