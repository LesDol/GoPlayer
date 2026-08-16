<template>
  <q-page class="p-4 md:p-8 max-w-6xl mx-auto">
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6 fade-in">
      <div>
        <h1 class="text-2xl font-bold text-white">Альбомы</h1>
        <p class="text-neutral-400 text-sm mt-1">Вся коллекция</p>
      </div>
      <q-btn color="primary" icon="add" label="Добавить альбом" unelevated @click="showDialog = true" />
    </div>

    <div class="flex flex-wrap gap-3 mb-6">
      <q-input
        v-model="filterSearch"
        label="Поиск"
        outlined
        dense
        dark
        clearable
        class="w-48"
        debounce="300"
        @update:model-value="loadAlbums"
      >
        <template #prepend>
          <q-icon name="search" />
        </template>
      </q-input>
      <q-select
        v-model="filterArtist"
        :options="artistOptions"
        label="Исполнитель"
        clearable
        emit-value
        map-options
        outlined
        dense
        dark
        class="w-48"
        @update:model-value="loadAlbums"
      />
      <YearPicker
        v-model="filterYear"
        label="Год"
        dense
        clearable
        class="w-36"
        @update:model-value="loadAlbums"
      />
      <q-select
        v-model="filterGenre"
        :options="genreOptions"
        label="Жанр"
        clearable
        emit-value
        map-options
        outlined
        dense
        dark
        class="w-44"
        @update:model-value="loadAlbums"
      />
    </div>

    <q-inner-loading :showing="store.loading">
      <q-spinner-dots size="40px" color="white" />
    </q-inner-loading>

    <div v-if="!store.loading && !store.albums.length" class="text-center py-12 text-neutral-500">
      Альбомы не найдены
    </div>

    <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
      <AlbumCard v-for="album in store.albums" :key="album.id" :album="album" />
    </div>

    <AlbumFormDialog v-model="showDialog" @created="loadAlbums" />
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useCatalogStore } from '@/stores/catalog'
import AlbumCard from '@/components/AlbumCard.vue'
import AlbumFormDialog from '@/components/AlbumFormDialog.vue'
import YearPicker from '@/components/YearPicker.vue'

const store = useCatalogStore()
const showDialog = ref(false)
const filterSearch = ref('')
const filterArtist = ref(null)
const filterYear = ref(null)
const filterGenre = ref(null)

const artistOptions = computed(() =>
  store.artists.map((a) => ({ label: a.name, value: a.id })),
)
const genreOptions = computed(() =>
  store.genres.map((g) => ({ label: g.name, value: g.id })),
)

async function loadAlbums() {
  const params = {}
  if (filterSearch.value) params.search = filterSearch.value
  if (filterArtist.value) params.artist = filterArtist.value
  if (filterYear.value) params.year = filterYear.value
  if (filterGenre.value) params.genre = filterGenre.value
  await store.fetchAlbums(params)
}

onMounted(async () => {
  await Promise.all([store.fetchArtists(), store.fetchGenres()])
  await loadAlbums()
})
</script>
