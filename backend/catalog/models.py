from django.db import models


class Genre(models.Model):
    name = models.CharField('Жанр', max_length=100, unique=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Жанр'
        verbose_name_plural = 'Жанры'

    def __str__(self):
        return self.name


class Artist(models.Model):
    name = models.CharField('Имя', max_length=255, unique=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Исполнитель'
        verbose_name_plural = 'Исполнители'

    def __str__(self):
        return self.name


class Song(models.Model):
    title = models.CharField('Название', max_length=255)
    artist = models.ForeignKey(
        Artist,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='songs',
        verbose_name='Исполнитель',
    )
    genre = models.ForeignKey(
        Genre,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='songs',
        verbose_name='Жанр',
    )
    audio_file = models.FileField('Аудиофайл', upload_to='songs/', null=True, blank=True)
    cover_image = models.ImageField('Обложка', upload_to='covers/songs/', null=True, blank=True)
    duration = models.PositiveIntegerField('Длительность (сек)', null=True, blank=True)

    class Meta:
        ordering = ['title']
        verbose_name = 'Песня'
        verbose_name_plural = 'Песни'

    def __str__(self):
        return self.title

    @property
    def has_audio(self):
        return bool(self.audio_file)


class Album(models.Model):
    title = models.CharField('Название', max_length=255)
    artist = models.ForeignKey(
        Artist,
        on_delete=models.CASCADE,
        related_name='albums',
        verbose_name='Исполнитель',
    )
    release_year = models.PositiveIntegerField('Год выпуска', null=True, blank=True)
    genre = models.ForeignKey(
        Genre,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='albums',
        verbose_name='Жанр',
    )
    cover_image = models.ImageField('Обложка', upload_to='covers/albums/', null=True, blank=True)

    class Meta:
        ordering = ['-release_year', 'title']
        unique_together = ('title', 'artist')
        verbose_name = 'Альбом'
        verbose_name_plural = 'Альбомы'

    def __str__(self):
        year = f' ({self.release_year})' if self.release_year else ''
        return f'{self.artist.name} — {self.title}{year}'

    def get_cover_field(self):
        if self.cover_image:
            return self.cover_image
        for track in self.tracks.select_related('song').order_by('track_number'):
            if track.song.cover_image:
                return track.song.cover_image
        return None


class Catalog(models.Model):
    title = models.CharField('Название', max_length=255)
    description = models.TextField('Описание', blank=True)
    genre = models.ForeignKey(
        Genre,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='catalogs',
        verbose_name='Жанр',
    )
    albums = models.ManyToManyField(
        Album,
        related_name='catalogs',
        blank=True,
        verbose_name='Альбомы',
    )

    class Meta:
        ordering = ['title']
        verbose_name = 'Каталог'
        verbose_name_plural = 'Каталоги'

    def __str__(self):
        return self.title


class AlbumTrack(models.Model):
    """Связь песни с альбомом. Одна песня может входить в разные альбомы."""

    album = models.ForeignKey(
        Album,
        on_delete=models.CASCADE,
        related_name='tracks',
        verbose_name='Альбом',
    )
    song = models.ForeignKey(
        Song,
        on_delete=models.CASCADE,
        related_name='album_appearances',
        verbose_name='Песня',
    )
    track_number = models.PositiveIntegerField('Порядковый номер')

    class Meta:
        ordering = ['track_number']
        unique_together = [
            ('album', 'track_number'),
            ('album', 'song'),
        ]
        verbose_name = 'Трек в альбоме'
        verbose_name_plural = 'Треки в альбомах'

    def __str__(self):
        return f'{self.track_number}. {self.song.title}'
