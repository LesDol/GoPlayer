import io
import urllib.request
from pathlib import Path

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Album, AlbumTrack, Artist, Catalog, Genre, Song

try:
    from mutagen.mp3 import MP3
    from mutagen.id3 import ID3, TIT2, TPE1, TALB, TDRC, TCON
except ImportError:
    MP3 = None
    ID3 = None

FIXTURES_DIR = Path(__file__).resolve().parent.parent.parent / 'fixtures' / 'demo'
SOUNDHELIX_BASE = 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-{}.mp3'

SAMPLE_LIBRARY = [
    # Pink Floyd — The Dark Side of the Moon
    {'title': 'Speak to Me', 'artist': 'Pink Floyd', 'album': 'The Dark Side of the Moon', 'year': 1973, 'genre': 'Прогрессив-рок', 'track': 1, 'helix': 1},
    {'title': 'Breathe', 'artist': 'Pink Floyd', 'album': 'The Dark Side of the Moon', 'year': 1973, 'genre': 'Прогрессив-рок', 'track': 2, 'helix': 2},
    {'title': 'Time', 'artist': 'Pink Floyd', 'album': 'The Dark Side of the Moon', 'year': 1973, 'genre': 'Прогрессив-рок', 'track': 4, 'helix': 3},
    {'title': 'Money', 'artist': 'Pink Floyd', 'album': 'The Dark Side of the Moon', 'year': 1973, 'genre': 'Прогрессив-рок', 'track': 6, 'helix': 4},
    {'title': 'Wish You Were Here', 'artist': 'Pink Floyd', 'album': 'Wish You Were Here', 'year': 1975, 'genre': 'Прогрессив-рок', 'track': 1, 'helix': 5},
    {'title': 'Shine On You Crazy Diamond', 'artist': 'Pink Floyd', 'album': 'Wish You Were Here', 'year': 1975, 'genre': 'Прогрессив-рок', 'track': 2, 'helix': 6},
    # The Beatles — Abbey Road
    {'title': 'Come Together', 'artist': 'The Beatles', 'album': 'Abbey Road', 'year': 1969, 'genre': 'Рок', 'track': 1, 'helix': 7},
    {'title': 'Something', 'artist': 'The Beatles', 'album': 'Abbey Road', 'year': 1969, 'genre': 'Рок', 'track': 2, 'helix': 8},
    {'title': 'Here Comes the Sun', 'artist': 'The Beatles', 'album': 'Abbey Road', 'year': 1969, 'genre': 'Рок', 'track': 3, 'helix': 9},
    {'title': 'Let It Be', 'artist': 'The Beatles', 'album': 'Let It Be', 'year': 1970, 'genre': 'Рок', 'track': 1, 'helix': 10},
    {'title': 'Hey Jude', 'artist': 'The Beatles', 'album': 'Hey Jude', 'year': 1968, 'genre': 'Поп', 'track': 1, 'helix': 11},
    # Queen — A Night at the Opera
    {'title': 'Bohemian Rhapsody', 'artist': 'Queen', 'album': 'A Night at the Opera', 'year': 1975, 'genre': 'Рок', 'track': 1, 'helix': 12},
    {'title': 'Love of My Life', 'artist': 'Queen', 'album': 'A Night at the Opera', 'year': 1975, 'genre': 'Рок', 'track': 2, 'helix': 13},
    {'title': 'We Will Rock You', 'artist': 'Queen', 'album': 'News of the World', 'year': 1977, 'genre': 'Рок', 'track': 1, 'helix': 14},
    # Led Zeppelin
    {'title': 'Stairway to Heaven', 'artist': 'Led Zeppelin', 'album': 'Led Zeppelin IV', 'year': 1971, 'genre': 'Рок', 'track': 1, 'helix': 15},
    {'title': 'Whole Lotta Love', 'artist': 'Led Zeppelin', 'album': 'Led Zeppelin II', 'year': 1969, 'genre': 'Рок', 'track': 1, 'helix': 16},
    # Nirvana
    {'title': 'Smells Like Teen Spirit', 'artist': 'Nirvana', 'album': 'Nevermind', 'year': 1991, 'genre': 'Гранж', 'track': 1, 'helix': 1},
    {'title': 'Come As You Are', 'artist': 'Nirvana', 'album': 'Nevermind', 'year': 1991, 'genre': 'Гранж', 'track': 2, 'helix': 2},
    # Radiohead
    {'title': 'Creep', 'artist': 'Radiohead', 'album': 'Pablo Honey', 'year': 1993, 'genre': 'Альтернатива', 'track': 1, 'helix': 3},
    {'title': 'Karma Police', 'artist': 'Radiohead', 'album': 'OK Computer', 'year': 1997, 'genre': 'Альтернатива', 'track': 2, 'helix': 4},
    # Daft Punk
    {'title': 'Get Lucky', 'artist': 'Daft Punk', 'album': 'Random Access Memories', 'year': 2013, 'genre': 'Электроника', 'track': 1, 'helix': 5},
    {'title': 'Around the World', 'artist': 'Daft Punk', 'album': 'Homework', 'year': 1997, 'genre': 'Электроника', 'track': 1, 'helix': 6},
    # Amy Winehouse
    {'title': 'Rehab', 'artist': 'Amy Winehouse', 'album': 'Back to Black', 'year': 2006, 'genre': 'Соул', 'track': 1, 'helix': 7},
    {'title': 'Back to Black', 'artist': 'Amy Winehouse', 'album': 'Back to Black', 'year': 2006, 'genre': 'Соул', 'track': 2, 'helix': 8},
    # Michael Jackson
    {'title': 'Billie Jean', 'artist': 'Michael Jackson', 'album': 'Thriller', 'year': 1982, 'genre': 'Поп', 'track': 1, 'helix': 9},
    {'title': 'Beat It', 'artist': 'Michael Jackson', 'album': 'Thriller', 'year': 1982, 'genre': 'Поп', 'track': 2, 'helix': 10},
]

CATALOGS = [
    {
        'title': 'Избранное',
        'description': 'Лучшие альбомы коллекции',
        'albums': ['The Dark Side of the Moon', 'Abbey Road', 'Nevermind'],
    },
    {
        'title': 'Классика рока',
        'description': 'Легендарные записи 60–80-х',
        'albums': ['Led Zeppelin IV', 'A Night at the Opera', 'Wish You Were Here'],
    },
    {
        'title': 'Современные хиты',
        'description': 'Поп и электроника',
        'albums': ['Random Access Memories', 'Back to Black', 'Thriller'],
    },
]


def download_audio(helix_num, dest_path):
    if dest_path.exists() and dest_path.stat().st_size > 10000:
        return dest_path.read_bytes()
    url = SOUNDHELIX_BASE.format(helix_num)
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'GoPlayer/1.0'})
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        dest_path.write_bytes(data)
        return data
    except Exception:
        return None


def tag_mp3(data, track):
    if not MP3 or not data:
        return data
    try:
        buf = io.BytesIO(data)
        audio = MP3(buf)
        if audio.tags is None:
            audio.add_tags()
        audio.tags.delall('TIT2')
        audio.tags.delall('TPE1')
        audio.tags.delall('TALB')
        audio.tags.add(TIT2(encoding=3, text=track['title']))
        audio.tags.add(TPE1(encoding=3, text=track['artist']))
        audio.tags.add(TALB(encoding=3, text=track['album']))
        audio.tags.add(TDRC(encoding=3, text=str(track['year'])))
        audio.tags.add(TCON(encoding=3, text=track['genre']))
        out = io.BytesIO()
        audio.save(out)
        return out.getvalue()
    except Exception:
        return data


def get_duration(data):
    if not MP3 or not data:
        return 240
    try:
        audio = MP3(io.BytesIO(data))
        return int(audio.info.length) if audio.info.length else 240
    except Exception:
        return 240


class Command(BaseCommand):
    help = 'Load sample library with real song metadata and demo audio (SoundHelix, royalty-free)'

    def add_arguments(self, parser):
        parser.add_argument('--force', action='store_true', help='Re-download and re-attach all audio')

    @transaction.atomic
    def handle(self, *args, **options):
        force = options['force']
        FIXTURES_DIR.mkdir(parents=True, exist_ok=True)
        attached = 0

        for track in SAMPLE_LIBRARY:
            artist, _ = Artist.objects.get_or_create(name=track['artist'])
            genre, _ = Genre.objects.get_or_create(name=track['genre'])
            album, _ = Album.objects.get_or_create(
                title=track['album'],
                artist=artist,
                defaults={'release_year': track['year'], 'genre': genre},
            )
            if not album.genre:
                album.genre = genre
                album.save(update_fields=['genre'])

            song, created = Song.objects.get_or_create(
                title=track['title'],
                artist=artist,
                defaults={'genre': genre},
            )
            if not song.genre:
                song.genre = genre

            filename = f"{track['artist'].replace(' ', '_')}_{track['title'].replace(' ', '_')}.mp3"
            dest = FIXTURES_DIR / filename

            if force or not song.audio_file:
                raw = download_audio(track['helix'], dest)
                if raw:
                    tagged = tag_mp3(raw, track)
                    song.duration = get_duration(tagged)
                    song.audio_file.save(filename, ContentFile(tagged), save=False)
                    attached += 1
                    self.stdout.write(f'  + {track["artist"]} — {track["title"]}')
                else:
                    self.stdout.write(self.style.WARNING(f'  ! skip audio: {track["title"]}'))

            song.save()

            AlbumTrack.objects.get_or_create(
                album=album,
                song=song,
                defaults={'track_number': track['track']},
            )

        for cat_data in CATALOGS:
            catalog, _ = Catalog.objects.get_or_create(
                title=cat_data['title'],
                defaults={'description': cat_data['description']},
            )
            catalog.description = cat_data['description']
            catalog.save(update_fields=['description'])
            for album_title in cat_data['albums']:
                album = Album.objects.filter(title=album_title).first()
                if album:
                    catalog.albums.add(album)

        self.stdout.write(self.style.SUCCESS(
            f'Sample library ready: {len(SAMPLE_LIBRARY)} songs, {attached} audio files attached'
        ))
