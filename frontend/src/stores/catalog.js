import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api'

export const useCatalogStore = defineStore('catalog', () => {
  const artists = ref([])
  const albums = ref([])
  const songs = ref([])
  const catalogs = ref([])
  const genres = ref([])
  const homeData = ref(null)
  const loading = ref(false)
  const error = ref(null)

  async function fetchHome() {
    loading.value = true
    error.value = null
    try {
      const { data } = await api.get('/home/')
      homeData.value = data
      return data
    } catch (e) {
      error.value = e.message
      return null
    } finally {
      loading.value = false
    }
  }

  async function fetchArtists(params = {}) {
    loading.value = true
    try {
      const { data } = await api.get('/artists/', { params })
      artists.value = data.results ?? data
    } catch (e) {
      error.value = e.message
    } finally {
      loading.value = false
    }
  }

  async function fetchArtist(id) {
    loading.value = true
    try {
      const { data } = await api.get(`/artists/${id}/`)
      return data
    } catch (e) {
      error.value = e.message
      return null
    } finally {
      loading.value = false
    }
  }

  async function fetchAlbums(params = {}) {
    loading.value = true
    try {
      const { data } = await api.get('/albums/', { params })
      albums.value = data.results ?? data
    } catch (e) {
      error.value = e.message
    } finally {
      loading.value = false
    }
  }

  async function fetchAlbum(id) {
    loading.value = true
    try {
      const { data } = await api.get(`/albums/${id}/`)
      return data
    } catch (e) {
      error.value = e.message
      return null
    } finally {
      loading.value = false
    }
  }

  async function fetchSongs(params = {}) {
    loading.value = true
    try {
      const { data } = await api.get('/songs/', { params })
      songs.value = data.results ?? data
    } catch (e) {
      error.value = e.message
    } finally {
      loading.value = false
    }
  }

  async function fetchSong(id) {
    loading.value = true
    try {
      const { data } = await api.get(`/songs/${id}/`)
      return data
    } catch (e) {
      error.value = e.message
      return null
    } finally {
      loading.value = false
    }
  }

  async function fetchCatalogs() {
    const { data } = await api.get('/catalogs/')
    catalogs.value = data.results ?? data
    return catalogs.value
  }

  async function fetchGenres() {
    const { data } = await api.get('/genres/')
    genres.value = data.results ?? data
    return genres.value
  }

  async function createArtist(name) {
    const { data } = await api.post('/artists/', { name })
    artists.value.push(data)
    return data
  }

  async function updateArtist(id, payload) {
    const { data } = await api.patch(`/artists/${id}/`, payload)
    const idx = artists.value.findIndex((a) => a.id === id)
    if (idx >= 0) artists.value[idx] = { ...artists.value[idx], ...data }
    return data
  }

  async function deleteArtist(id) {
    await api.delete(`/artists/${id}/`)
    artists.value = artists.value.filter((a) => a.id !== id)
  }

  async function createAlbum(payload) {
    const { data } = await api.post('/albums/', payload)
    albums.value.unshift(data)
    return data
  }

  async function updateAlbum(id, payload) {
    const { data } = await api.patch(`/albums/${id}/`, payload)
    const idx = albums.value.findIndex((a) => a.id === id)
    if (idx >= 0) albums.value[idx] = { ...albums.value[idx], ...data }
    return data
  }

  async function createCatalog(payload) {
    const { data } = await api.post('/catalogs/', payload)
    catalogs.value.push(data)
    return data
  }

  async function updateCatalog(id, payload) {
    const { data } = await api.patch(`/catalogs/${id}/`, payload)
    const idx = catalogs.value.findIndex((c) => c.id === id)
    if (idx >= 0) catalogs.value[idx] = data
    return data
  }

  async function deleteCatalog(id) {
    await api.delete(`/catalogs/${id}/`)
    catalogs.value = catalogs.value.filter((c) => c.id !== id)
  }

  async function uploadSong(file, extra = {}) {
    const form = new FormData()
    form.append('audio_file', file)
    Object.entries(extra).forEach(([k, v]) => {
      if (v !== null && v !== undefined && v !== '') form.append(k, v)
    })
    const { data } = await api.post('/songs/upload/', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    songs.value.unshift(data)
    return data
  }

  async function updateSong(id, payload) {
    const { data } = await api.patch(`/songs/${id}/`, payload)
    const idx = songs.value.findIndex((s) => s.id === id)
    if (idx >= 0) songs.value[idx] = { ...songs.value[idx], ...data }
    return data
  }

  async function deleteSong(id) {
    await api.delete(`/songs/${id}/`)
    songs.value = songs.value.filter((s) => s.id !== id)
  }

  async function addSongToAlbum(songId, payload) {
    const { data } = await api.post(`/songs/${songId}/add_to_album/`, payload)
    return data
  }

  async function deleteAlbum(id) {
    await api.delete(`/albums/${id}/`)
    albums.value = albums.value.filter((a) => a.id !== id)
  }

  async function addTrackToAlbum(albumId, songId) {
    const { data } = await api.post(`/albums/${albumId}/add_track/`, { song_id: songId })
    return data
  }

  async function removeTrackFromAlbum(albumId, payload) {
    const { data } = await api.post(`/albums/${albumId}/remove_track/`, payload)
    return data
  }

  return {
    artists,
    albums,
    songs,
    catalogs,
    genres,
    homeData,
    loading,
    error,
    fetchHome,
    fetchArtists,
    fetchArtist,
    fetchAlbums,
    fetchAlbum,
    fetchSongs,
    fetchSong,
    fetchCatalogs,
    fetchGenres,
    createArtist,
    updateArtist,
    deleteArtist,
    createAlbum,
    updateAlbum,
    createCatalog,
    updateCatalog,
    deleteCatalog,
    uploadSong,
    updateSong,
    deleteSong,
    addSongToAlbum,
    deleteAlbum,
    addTrackToAlbum,
    removeTrackFromAlbum,
  }
})
