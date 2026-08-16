from pathlib import Path

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from catalog.models import Album, Artist, Genre, Song

FIXTURES_DIR = Path(__file__).resolve().parent.parent.parent / 'fixtures' / 'demo'

DEMO_TRACKS = [
    {
        'song_title': 'Time',
        'artist_name': 'Pink Floyd',
        'album_title': 'The Dark Side of the Moon',
        'release_year': 1973,
        'genre_name': 'Прогрессив-рок',
        'duration': 420,
        'filename': 'time.mp3',
    },
    {
        'song_title': 'Money',
        'artist_name': 'Pink Floyd',
        'album_title': 'The Dark Side of the Moon',
        'release_year': 1973,
        'genre_name': 'Прогрессив-рок',
        'duration': 382,
        'filename': 'money.mp3',
    },
    {
        'song_title': 'Wish You Were Here',
        'artist_name': 'Pink Floyd',
        'album_title': 'Wish You Were Here',
        'release_year': 1975,
        'genre_name': 'Прогрессив-рок',
        'duration': 334,
        'filename': 'wish_you_were_here.mp3',
    },
    {
        'song_title': 'Come Together',
        'artist_name': 'The Beatles',
        'album_title': 'Abbey Road',
        'release_year': 1969,
        'genre_name': 'Рок',
        'duration': 259,
        'filename': 'come_together.mp3',
    },
    # Дополнительные реальные альбомы для теста
    {
        'song_title': 'Paranoid Android',
        'artist_name': 'Radiohead',
        'album_title': 'OK Computer',
        'release_year': 1997,
        'genre_name': 'Альтернативный рок',
        'duration': 388,
        'filename': 'paranoid_android.mp3',
    },
    {
        'song_title': 'No Surprises',
        'artist_name': 'Radiohead',
        'album_title': 'OK Computer',
        'release_year': 1997,
        'genre_name': 'Альтернативный рок',
        'duration': 228,
        'filename': 'no_surprises.mp3',
    },
    {
        'song_title': 'Smells Like Teen Spirit',
        'artist_name': 'Nirvana',
        'album_title': 'Nevermind',
        'release_year': 1991,
        'genre_name': 'Гранж',
        'duration': 301,
        'filename': 'smells_like_teen_spirit.mp3',
    },
]

# Short silent MP3 suitable for demo playback in browsers.
MINIMAL_MP3 = (
    b'\xff\xfb\x90\x00' + b'\x00' * 128
) * 40


def build_demo_mp3(track):
    candidates = [
        FIXTURES_DIR / track['filename'],
        FIXTURES_DIR / f"{track['artist_name'].replace(' ', '_')}_{track['song_title'].replace(' ', '_')}.mp3",
    ]
    for fixture_path in candidates:
        if fixture_path.exists():
            return fixture_path.read_bytes()
    return MINIMAL_MP3


class Command(BaseCommand):
    help = 'Attach demo audio files to seed songs (Pink Floyd, The Beatles)'

    def handle(self, *args, **options):
        updated = 0
        for track in DEMO_TRACKS:
            artist, _ = Artist.objects.get_or_create(name=track['artist_name'])
            genre, _ = Genre.objects.get_or_create(name=track['genre_name'])
            album, _ = Album.objects.get_or_create(
                title=track['album_title'],
                artist=artist,
                defaults={'release_year': track['release_year'], 'genre': genre},
            )

            song = Song.objects.filter(title=track['song_title']).first()
            if not song:
                song = Song.objects.create(
                    title=track['song_title'],
                    artist=artist,
                    genre=genre,
                    duration=track['duration'],
                )
            else:
                song.artist = song.artist or artist
                song.genre = song.genre or genre
                song.duration = song.duration or track['duration']

            if not song.audio_file:
                mp3_data = build_demo_mp3(track)
                song.audio_file.save(track['filename'], ContentFile(mp3_data), save=False)
                updated += 1

            song.save()
            self.stdout.write(f'  OK {track["song_title"]} — audio ready')

        self.stdout.write(self.style.SUCCESS(f'Demo audio loaded ({updated} new files attached)'))
