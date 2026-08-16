from django.db import migrations


def load_seed_data(apps, schema_editor):
    Artist = apps.get_model('catalog', 'Artist')
    Song = apps.get_model('catalog', 'Song')
    Album = apps.get_model('catalog', 'Album')
    AlbumTrack = apps.get_model('catalog', 'AlbumTrack')

    pink_floyd = Artist.objects.create(name='Pink Floyd')
    beatles = Artist.objects.create(name='The Beatles')
    radiohead = Artist.objects.create(name='Radiohead')
    nirvana = Artist.objects.create(name='Nirvana')

    dark_side = Album.objects.create(
        title='The Dark Side of the Moon',
        artist=pink_floyd,
        release_year=1973,
    )
    wish_you = Album.objects.create(
        title='Wish You Were Here',
        artist=pink_floyd,
        release_year=1975,
    )
    abbey_road = Album.objects.create(
        title='Abbey Road',
        artist=beatles,
        release_year=1969,
    )
    ok_computer = Album.objects.create(
        title='OK Computer',
        artist=radiohead,
        release_year=1997,
    )
    nevermind = Album.objects.create(
        title='Nevermind',
        artist=nirvana,
        release_year=1991,
    )

    time_song = Song.objects.create(title='Time')
    money_song = Song.objects.create(title='Money')
    wish_song = Song.objects.create(title='Wish You Were Here')
    come_together = Song.objects.create(title='Come Together')
    paranoid_android = Song.objects.create(title='Paranoid Android')
    smells_like = Song.objects.create(title='Smells Like Teen Spirit')

    AlbumTrack.objects.create(album=dark_side, song=time_song, track_number=4)
    AlbumTrack.objects.create(album=dark_side, song=money_song, track_number=6)
    AlbumTrack.objects.create(album=wish_you, song=wish_song, track_number=1)
    AlbumTrack.objects.create(album=abbey_road, song=come_together, track_number=1)
    # Одна песня в разных альбомах с разными номерами
    AlbumTrack.objects.create(album=wish_you, song=time_song, track_number=5)

    AlbumTrack.objects.create(album=ok_computer, song=paranoid_android, track_number=2)
    AlbumTrack.objects.create(album=nevermind, song=smells_like, track_number=1)


def unload_seed_data(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(load_seed_data, unload_seed_data),
    ]
