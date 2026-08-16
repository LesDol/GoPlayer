from django.db import migrations


def seed_genres_and_catalogs(apps, schema_editor):
    Genre = apps.get_model('catalog', 'Genre')
    Catalog = apps.get_model('catalog', 'Catalog')
    Album = apps.get_model('catalog', 'Album')
    Song = apps.get_model('catalog', 'Song')
    Artist = apps.get_model('catalog', 'Artist')

    rock = Genre.objects.create(name='Рок')
    Genre.objects.create(name='Прогрессив-рок')

    pink_floyd = Artist.objects.get(name='Pink Floyd')
    beatles = Artist.objects.get(name='The Beatles')

    for song in Song.objects.all():
        if song.title in ('Time', 'Money', 'Wish You Were Here'):
            song.artist = pink_floyd
            song.genre = rock
            song.save()
        elif song.title == 'Come Together':
            song.artist = beatles
            song.genre = rock
            song.save()

    for album in Album.objects.all():
        album.genre = rock
        album.save()

    featured = Catalog.objects.create(
        title='Избранное',
        description='Лучшие альбомы коллекции',
        genre=rock,
    )
    for album in Album.objects.all():
        featured.albums.add(album)

    Catalog.objects.create(
        title='Классика рока',
        description='Легендарные записи',
        genre=rock,
    ).albums.set(Album.objects.filter(artist=pink_floyd))


def reverse_seed(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0003_genre_catalog_media'),
    ]

    operations = [
        migrations.RunPython(seed_genres_and_catalogs, reverse_seed),
    ]
