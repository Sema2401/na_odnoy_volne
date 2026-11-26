# =============== импорты и клиент
import os
import re

from yandex_music import Client

client = Client(os.environ["YM_TOKEN"]).init()
# ===============


# =============== поиск айди
def _norm(s):
    return re.sub(r"[^\w]+", " ", (s or "").casefold()).strip()


def _same(a, b):
    a, b = _norm(a), _norm(b)
    return bool(a) and bool(b) and (a == b or a in b or b in a)


def find_track_id(artist, title):
    try:
        res = client.search(f"{artist} {title}", type_="track")
    except Exception:
        return None

    if not res or not res.tracks or not res.tracks.results:
        return None

    for track in res.tracks.results:
        if not _same(track.title, title):
            continue
        artists = track.artists or []
        names = " ".join(a.name for a in artists)
        if _same(names, artist) or any(_same(a.name, artist) for a in artists):
            return str(track.id)

    return None
# ===============


# =============== жанр по айди
UNKNOWN_GENRE = "other"


def get_track_genre(track_id):
    if not track_id:
        return UNKNOWN_GENRE

    try:
        tracks = client.tracks([track_id])
    except Exception:
        return UNKNOWN_GENRE

    if not tracks:
        return UNKNOWN_GENRE

    for album in tracks[0].albums or []:
        if album.genre:
            return album.genre

    return UNKNOWN_GENRE
# ===============


# =============== сортировка
def sort_by_genre(tracks):
    groups = {}
    for track in tracks:
        genre = track.get("genre") or UNKNOWN_GENRE
        item = {k: v for k, v in track.items() if k != "genre"}
        groups.setdefault(genre, []).append(item)

    genres = sorted(groups, key=lambda g: (g == UNKNOWN_GENRE, g.casefold()))

    return [{"genre": g, "tracks": groups[g]} for g in genres]
# ===============


# =============== главная функция
def sort_waves_by_genre(waves):
    tracks = []
    for wave in waves:
        artist = wave.get("artist", "")
        title = wave.get("title", "")
        track_id = find_track_id(artist, title)
        tracks.append(
            {
                "track_id": track_id,
                "title": title,
                "artist": artist,
                "user_id": wave.get("user_id"),
                "genre": get_track_genre(track_id),
            }
        )

    return sort_by_genre(tracks)
# ===============
