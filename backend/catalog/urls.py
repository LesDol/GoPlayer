from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AlbumViewSet, ArtistViewSet, CatalogViewSet, GenreViewSet, HomeView, SongViewSet

router = DefaultRouter()
router.register('artists', ArtistViewSet)
router.register('albums', AlbumViewSet)
router.register('songs', SongViewSet)
router.register('catalogs', CatalogViewSet)
router.register('genres', GenreViewSet)

urlpatterns = [
    path('home/', HomeView.as_view(), name='home'),
    path('', include(router.urls)),
]
