from rest_framework import serializers

from .models import Album, AlbumTrack, Artist, Catalog, Genre, Song


def build_media_url(request, file_field):
    """Return a media URL suitable for frontend proxying.

    Prefer relative paths (file_field.url) so the frontend (nginx) can proxy
    /media/ requests to the backend. Absolute backend URLs would point to
    port 8000 and bypass frontend proxying which can cause cross-origin
    issues and make URLs inaccessible from the frontend origin.
    """
    if file_field and hasattr(file_field, 'url'):
        # Return the relative URL (e.g. /media/songs/...) so frontend at :3000
        # requests it and nginx proxy will forward to the backend.
        return file_field.url
    return None


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ['id', 'name']


class ArtistSerializer(serializers.ModelSerializer):
    albums_count = serializers.SerializerMethodField()

    class Meta:
        model = Artist
        fields = ['id', 'name', 'albums_count']

    def get_albums_count(self, obj):
        return obj.albums.count()


class ArtistDetailSerializer(serializers.ModelSerializer):
    albums = serializers.SerializerMethodField()
    songs = serializers.SerializerMethodField()

    class Meta:
        model = Artist
        fields = ['id', 'name', 'albums', 'songs']

    def get_albums(self, obj):
        request = self.context.get('request')
        albums = obj.albums.select_related('artist', 'genre').prefetch_related('tracks__song')
        return AlbumListSerializer(albums, many=True, context={'request': request}).data

    def get_songs(self, obj):
        request = self.context.get('request')
        songs = obj.songs.select_related('artist', 'genre')
        return SongListSerializer(songs, many=True, context={'request': request}).data


class SongListSerializer(serializers.ModelSerializer):
    artist_name = serializers.CharField(source='artist.name', read_only=True, default=None)
    genre_name = serializers.CharField(source='genre.name', read_only=True, default=None)
    cover_url = serializers.SerializerMethodField()
    audio_url = serializers.SerializerMethodField()
    has_audio = serializers.BooleanField(read_only=True)

    class Meta:
        model = Song
        fields = [
            'id', 'title', 'artist', 'artist_name', 'genre', 'genre_name',
            'duration', 'cover_url', 'audio_url', 'has_audio',
        ]

    def get_cover_url(self, obj):
        return build_media_url(self.context.get('request'), obj.cover_image)

    def get_audio_url(self, obj):
        return build_media_url(self.context.get('request'), obj.audio_file)


class SongDetailSerializer(SongListSerializer):
    album_appearances = serializers.SerializerMethodField()

    class Meta(SongListSerializer.Meta):
        fields = SongListSerializer.Meta.fields + ['album_appearances']

    def get_album_appearances(self, obj):
        request = self.context.get('request')
        appearances = obj.album_appearances.select_related('album', 'album__artist', 'album__genre')
        return [
            {
                'album_id': track.album.id,
                'album_title': track.album.title,
                'artist_id': track.album.artist_id,
                'artist_name': track.album.artist.name,
                'release_year': track.album.release_year,
                'track_number': track.track_number,
                'cover_url': build_media_url(request, track.album.get_cover_field()),
            }
            for track in appearances
        ]


class SongSerializer(SongListSerializer):
    class Meta(SongListSerializer.Meta):
        pass


class AlbumTrackSerializer(serializers.ModelSerializer):
    song = SongListSerializer(read_only=True)

    class Meta:
        model = AlbumTrack
        fields = ['id', 'track_number', 'song']


class AlbumTrackWriteSerializer(serializers.Serializer):
    track_number = serializers.IntegerField(min_value=1)
    song_title = serializers.CharField(max_length=255)


class AlbumListSerializer(serializers.ModelSerializer):
    artist_name = serializers.CharField(source='artist.name', read_only=True)
    artist_id = serializers.IntegerField(source='artist.id', read_only=True)
    genre_name = serializers.CharField(source='genre.name', read_only=True, default=None)
    tracks_count = serializers.SerializerMethodField()
    cover_url = serializers.SerializerMethodField()

    class Meta:
        model = Album
        fields = [
            'id', 'title', 'artist_id', 'artist_name', 'release_year',
            'genre', 'genre_name', 'tracks_count', 'cover_url',
        ]

    def get_tracks_count(self, obj):
        return obj.tracks.count()

    def get_cover_url(self, obj):
        return build_media_url(self.context.get('request'), obj.get_cover_field())


class AlbumSerializer(serializers.ModelSerializer):
    artist_name = serializers.CharField(source='artist.name', read_only=True)
    artist_id = serializers.PrimaryKeyRelatedField(
        queryset=Artist.objects.all(),
        source='artist',
        write_only=True,
        required=False,
    )
    genre_id = serializers.PrimaryKeyRelatedField(
        queryset=Genre.objects.all(),
        source='genre',
        write_only=True,
        required=False,
        allow_null=True,
    )
    genre_name = serializers.CharField(source='genre.name', read_only=True, default=None)
    tracks = AlbumTrackSerializer(many=True, read_only=True)
    tracks_data = AlbumTrackWriteSerializer(many=True, write_only=True, required=False)
    cover_url = serializers.SerializerMethodField()

    class Meta:
        model = Album
        fields = [
            'id', 'title', 'artist', 'artist_id', 'artist_name',
            'release_year', 'genre', 'genre_id', 'genre_name',
            'tracks', 'tracks_data', 'cover_url', 'cover_image',
        ]
        read_only_fields = ['artist']

    def get_cover_url(self, obj):
        return build_media_url(self.context.get('request'), obj.get_cover_field())

    def create(self, validated_data):
        tracks_data = validated_data.pop('tracks_data', [])
        album = Album.objects.create(**validated_data)
        self._sync_tracks(album, tracks_data)
        return album

    def update(self, instance, validated_data):
        tracks_data = validated_data.pop('tracks_data', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if tracks_data is not None:
            instance.tracks.all().delete()
            self._sync_tracks(instance, tracks_data)
        return instance

    def _sync_tracks(self, album, tracks_data):
        for track_data in tracks_data:
            song, _ = Song.objects.get_or_create(
                title=track_data['song_title'],
                defaults={'artist': album.artist},
            )
            AlbumTrack.objects.create(
                album=album,
                song=song,
                track_number=track_data['track_number'],
            )


class CatalogSerializer(serializers.ModelSerializer):
    genre_name = serializers.CharField(source='genre.name', read_only=True, default=None)
    genre_id = serializers.PrimaryKeyRelatedField(
        queryset=Genre.objects.all(),
        source='genre',
        write_only=True,
        required=False,
        allow_null=True,
    )
    album_ids = serializers.PrimaryKeyRelatedField(
        queryset=Album.objects.all(),
        source='albums',
        many=True,
        write_only=True,
        required=False,
    )
    albums = AlbumListSerializer(many=True, read_only=True)

    class Meta:
        model = Catalog
        fields = ['id', 'title', 'description', 'genre', 'genre_id', 'genre_name', 'albums', 'album_ids']
