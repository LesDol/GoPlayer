from django.contrib import admin

from .models import Album, AlbumTrack, Artist, Catalog, Genre, Song


class AlbumTrackInline(admin.TabularInline):
    model = AlbumTrack
    extra = 1


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    search_fields = ['name']


@admin.register(Artist)
class ArtistAdmin(admin.ModelAdmin):
    list_display = ['name', 'albums_count']
    search_fields = ['name']

    @admin.display(description='Альбомов')
    def albums_count(self, obj):
        return obj.albums.count()


@admin.register(Song)
class SongAdmin(admin.ModelAdmin):
    list_display = ['title', 'artist', 'genre', 'duration', 'has_audio']
    list_filter = ['genre', 'artist']
    search_fields = ['title', 'artist__name']
    readonly_fields = ['duration']

    @admin.display(boolean=True, description='Аудио')
    def has_audio(self, obj):
        return obj.has_audio


@admin.register(Album)
class AlbumAdmin(admin.ModelAdmin):
    list_display = ['title', 'artist', 'release_year', 'genre']
    list_filter = ['release_year', 'genre', 'artist']
    search_fields = ['title', 'artist__name']
    inlines = [AlbumTrackInline]


@admin.register(Catalog)
class CatalogAdmin(admin.ModelAdmin):
    list_display = ['title', 'genre']
    filter_horizontal = ['albums']
    search_fields = ['title']


@admin.register(AlbumTrack)
class AlbumTrackAdmin(admin.ModelAdmin):
    list_display = ['album', 'track_number', 'song']
    list_filter = ['album']
