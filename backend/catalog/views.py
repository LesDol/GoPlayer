from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Album, AlbumTrack, Artist, Catalog, Genre, Song
from .serializers import (
    AlbumListSerializer,
    AlbumSerializer,
    ArtistDetailSerializer,
    ArtistSerializer,
    CatalogSerializer,
    GenreSerializer,
    SongDetailSerializer,
    SongListSerializer,
    SongSerializer,
)
from .utils import enrich_metadata, extract_metadata


class GenreViewSet(viewsets.ModelViewSet):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    search_fields = ['name']


class ArtistViewSet(viewsets.ModelViewSet):
    queryset = Artist.objects.all()
    serializer_class = ArtistSerializer
    search_fields = ['name']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return ArtistDetailSerializer
        return ArtistSerializer

    def get_serializer_context(self):
        return {**super().get_serializer_context(), 'request': self.request}


class SongViewSet(viewsets.ModelViewSet):
    queryset = Song.objects.select_related('artist', 'genre')
    search_fields = ['title', 'artist__name', 'genre__name']

    def get_serializer_class(self):
        if self.action == 'retrieve':
            return SongDetailSerializer
        if self.action in ('list', 'upload'):
            return SongListSerializer
        return SongSerializer

    def get_serializer_context(self):
        return {**super().get_serializer_context(), 'request': self.request}

    def get_queryset(self):
        qs = super().get_queryset()
        artist_id = self.request.query_params.get('artist')
        genre_id = self.request.query_params.get('genre')
        if artist_id:
            qs = qs.filter(artist_id=artist_id)
        if genre_id:
            qs = qs.filter(genre_id=genre_id)
        return qs

    @action(detail=True, methods=['get'])
    def albums(self, request, pk=None):
        song = self.get_object()
        appearances = song.album_appearances.select_related('album', 'album__artist')
        data = [
            {
                'album_id': track.album.id,
                'album_title': track.album.title,
                'artist_id': track.album.artist_id,
                'artist_name': track.album.artist.name,
                'release_year': track.album.release_year,
                'track_number': track.track_number,
            }
            for track in appearances
        ]
        return Response(data)

    @action(detail=False, methods=['post'], parser_classes=[MultiPartParser, FormParser])
    def upload(self, request):
        audio = request.FILES.get('audio_file')
        if not audio:
            return Response({'error': 'Файл не передан'}, status=status.HTTP_400_BAD_REQUEST)

        meta = extract_metadata(audio)
        title = request.data.get('title') or meta['title'] or audio.name.rsplit('.', 1)[0]
        artist_name = request.data.get('artist') or meta['artist']
        album_title = request.data.get('album') or meta['album']
        genre_name = request.data.get('genre') or meta['genre']
        year = request.data.get('year') or meta['year']

        if not genre_name or not year:
            try:
                enrich_metadata(meta)
                genre_name = genre_name or meta.get('genre')
                year = year or meta.get('year')
            except Exception:
                pass

        with transaction.atomic():
            artist = None
            if artist_name:
                artist, _ = Artist.objects.get_or_create(name=artist_name.strip())

            genre = None
            if genre_name:
                genre, _ = Genre.objects.get_or_create(name=genre_name.strip())

            song = Song(
                title=title.strip(),
                artist=artist,
                genre=genre,
                duration=meta['duration'],
            )
            song.audio_file = audio
            if meta['cover']:
                song.cover_image = meta['cover']
            song.save()

            album = None
            if album_title and artist:
                album, created = Album.objects.get_or_create(
                    title=album_title.strip(),
                    artist=artist,
                    defaults={
                        'release_year': int(year) if year else None,
                        'genre': genre,
                    },
                )
                if created and meta['cover']:
                    album.cover_image = meta['cover']
                    album.save(update_fields=['cover_image'])
                elif not album.cover_image and meta['cover']:
                    album.cover_image = meta['cover']
                    album.save(update_fields=['cover_image'])

                track_number = album.tracks.count() + 1
                AlbumTrack.objects.get_or_create(
                    album=album,
                    song=song,
                    defaults={'track_number': track_number},
                )

        serializer = SongListSerializer(song, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def add_to_album(self, request, pk=None):
        song = self.get_object()
        album_id = request.data.get('album_id')
        track_number = request.data.get('track_number')

        if not album_id:
            return Response({'error': 'Укажите альбом'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            album = Album.objects.get(pk=album_id)
        except Album.DoesNotExist:
            return Response({'error': 'Альбом не найден'}, status=status.HTTP_404_NOT_FOUND)

        if AlbumTrack.objects.filter(album=album, song=song).exists():
            return Response({'error': 'Песня уже есть в этом альбоме'}, status=status.HTTP_400_BAD_REQUEST)

        if track_number is None or track_number == '':
            track_number = album.tracks.count() + 1
        else:
            track_number = int(track_number)

        if AlbumTrack.objects.filter(album=album, track_number=track_number).exists():
            return Response(
                {'error': f'Трек #{track_number} уже занят в этом альбоме'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        AlbumTrack.objects.create(album=album, song=song, track_number=track_number)

        if not song.artist and album.artist:
            song.artist = album.artist
            song.save(update_fields=['artist'])
        if not song.genre and album.genre:
            song.genre = album.genre
            song.save(update_fields=['genre'])

        serializer = SongDetailSerializer(song, context={'request': request})
        return Response(serializer.data)


class AlbumViewSet(viewsets.ModelViewSet):
    queryset = Album.objects.select_related('artist', 'genre').prefetch_related('tracks__song')
    search_fields = ['title', 'artist__name']

    def get_serializer_class(self):
        if self.action == 'list':
            return AlbumListSerializer
        return AlbumSerializer

    def get_serializer_context(self):
        return {**super().get_serializer_context(), 'request': self.request}

    def get_queryset(self):
        qs = super().get_queryset()
        artist_id = self.request.query_params.get('artist')
        year = self.request.query_params.get('year')
        genre_id = self.request.query_params.get('genre')
        if artist_id:
            qs = qs.filter(artist_id=artist_id)
        if year:
            qs = qs.filter(release_year=year)
        if genre_id:
            qs = qs.filter(genre_id=genre_id)
        return qs

    @action(detail=True, methods=['post'])
    def add_track(self, request, pk=None):
        album = self.get_object()
        song_id = request.data.get('song_id')

        if not song_id:
            return Response({'error': 'Укажите песню'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            song = Song.objects.get(pk=song_id)
        except Song.DoesNotExist:
            return Response({'error': 'Песня не найдена'}, status=status.HTTP_404_NOT_FOUND)

        if AlbumTrack.objects.filter(album=album, song=song).exists():
            return Response({'error': 'Песня уже есть в этом альбоме'}, status=status.HTTP_400_BAD_REQUEST)

        track_number = album.tracks.count() + 1
        AlbumTrack.objects.create(album=album, song=song, track_number=track_number)

        serializer = AlbumSerializer(album, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def remove_track(self, request, pk=None):
        album = self.get_object()
        track_id = request.data.get('track_id')
        song_id = request.data.get('song_id')

        if not track_id and not song_id:
            return Response({'error': 'Укажите трек или песню'}, status=status.HTTP_400_BAD_REQUEST)

        qs = album.tracks.all()
        if track_id:
            qs = qs.filter(pk=track_id)
        else:
            qs = qs.filter(song_id=song_id)

        track = qs.first()
        if not track:
            return Response({'error': 'Трек не найден в альбоме'}, status=status.HTTP_404_NOT_FOUND)

        removed_number = track.track_number
        track.delete()

        for remaining in album.tracks.filter(track_number__gt=removed_number).order_by('track_number'):
            remaining.track_number -= 1
            remaining.save(update_fields=['track_number'])

        serializer = AlbumSerializer(album, context={'request': request})
        return Response(serializer.data)


class CatalogViewSet(viewsets.ModelViewSet):
    queryset = Catalog.objects.prefetch_related(
        'albums__artist', 'albums__genre', 'albums__tracks__song',
    ).select_related('genre')
    serializer_class = CatalogSerializer

    def get_serializer_context(self):
        return {**super().get_serializer_context(), 'request': self.request}


class HomeView(APIView):
    def get(self, request):
        catalogs = Catalog.objects.prefetch_related(
            'albums__artist', 'albums__genre', 'albums__tracks__song',
        ).select_related('genre')

        catalog_data = CatalogSerializer(catalogs, many=True, context={'request': request}).data

        genre_sections = []
        for genre in Genre.objects.prefetch_related('albums__artist', 'albums__tracks__song'):
            albums = genre.albums.all()[:12]
            if albums:
                genre_sections.append({
                    'genre_id': genre.id,
                    'genre_name': genre.name,
                    'albums': AlbumListSerializer(albums, many=True, context={'request': request}).data,
                })

        recent_albums = Album.objects.select_related('artist', 'genre').prefetch_related(
            'tracks__song',
        ).order_by('-id')[:12]

        return Response({
            'catalogs': catalog_data,
            'genre_sections': genre_sections,
            'recent_albums': AlbumListSerializer(
                recent_albums, many=True, context={'request': request},
            ).data,
        })
