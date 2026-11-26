import json
from sort_genres import sort_waves_by_genre

waves = [
    {"user_id": "u1", "artist": "Imagine Dragons", "title": "Believer"},
    {"user_id": "u2", "artist": "Metallica", "title": "Nothing Else Matters"},
    {"user_id": "u3", "artist": "Мот", "title": "Капли дождя"},
    {"user_id": "u4", "artist": "Какой-то Левый Артист", "title": "Несуществующий трек 123"},
]

print(json.dumps(sort_waves_by_genre(waves), ensure_ascii=False, indent=2))