import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'home',
    component: () => import('@/views/HomeView.vue'),
  },
  {
    path: '/albums',
    name: 'albums',
    component: () => import('@/views/AlbumsView.vue'),
  },
  {
    path: '/albums/:id',
    name: 'album-detail',
    component: () => import('@/views/AlbumDetailView.vue'),
    props: true,
  },
  {
    path: '/artists',
    name: 'artists',
    component: () => import('@/views/ArtistsView.vue'),
  },
  {
    path: '/artists/:id',
    name: 'artist-detail',
    component: () => import('@/views/ArtistDetailView.vue'),
    props: true,
  },
  {
    path: '/songs',
    name: 'songs',
    component: () => import('@/views/SongsView.vue'),
  },
  {
    path: '/songs/:id',
    name: 'song-detail',
    component: () => import('@/views/SongDetailView.vue'),
    props: true,
  },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
