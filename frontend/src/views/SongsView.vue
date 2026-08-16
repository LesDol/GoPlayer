<template>
  <q-page class="p-4 md:p-8 max-w-4xl mx-auto">
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6 fade-in">
      <div>
        <h1 class="text-2xl font-bold text-white">Песни</h1>

      </div>
      <q-btn color="primary" icon="upload" label="Загрузить" unelevated @click="showUpload = true" />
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
        @update:model-value="loadSongs"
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
        @update:model-value="loadSongs"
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
        @update:model-value="loadSongs"
      />
    </div>

    <q-inner-loading :showing="store.loading">
      <q-spinner-dots size="40px" color="white" />
    </q-inner-loading>

    <div v-if="!store.loading && !store.songs.length" class="text-center py-12 text-neutral-500">
      Песни не найдены
    </div>

    <q-list bordered dark class="glass-card">
      <q-item
        v-for="song in store.songs"
        :key="song.id"
        clickable
        class="hover:bg-white/5 transition-colors"
        @click="$router.push(`/songs/${song.id}`)"
      >
        <q-item-section avatar>
          <CoverImage :src="song.cover_url" :alt="song.title" variant="song" size="sm" rounded="sm" />
        </q-item-section>
        <q-item-section>
          <q-item-label class="text-white font-medium">{{ demoTitle(song.title) }}</q-item-label>
          <q-item-label caption>
            <router-link
              v-if="song.artist"
              :to="`/artists/${song.artist}`"
              class="link-hover text-neutral-400"
              @click.stop
            >
              {{ song.artist_name }}
            </router-link>
            <span v-if="song.genre_name"> · {{ song.genre_name }}</span>
          </q-item-label>
        </q-item-section>
        <q-item-section side>
          <span class="text-neutral-500 text-sm mr-2">{{ formatDuration(song.duration) }}</span>
          <q-btn
            v-if="song.has_audio"
            flat
            round
            dense
            icon="play_arrow"
            color="amber"
            @click.stop="player.playTrack(song)"
          />
        </q-item-section>
      </q-item>
    </q-list>

    <UploadSongDialog v-model="showUpload" @uploaded="loadSongs" />
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useCatalogStore } from '@/stores/catalog'
import { usePlayerStore } from '@/stores/player'
import { formatDuration } from '@/utils/media'
import CoverImage from '@/components/CoverImage.vue'
import UploadSongDialog from '@/components/UploadSongDialog.vue'
import { demoTitle } from '@/utils/demo'


const store = useCatalogStore()
const player = usePlayerStore()
const showUpload = ref(false)
const filterSearch = ref('')
const filterArtist = ref(null)
const filterGenre = ref(null)

const artistOptions = computed(() =>
  store.artists.map((a) => ({ label: a.name, value: a.id })),
)
const genreOptions = computed(() =>
  store.genres.map((g) => ({ label: g.name, value: g.id })),
)

async function loadSongs() {
  const params = {}
  if (filterSearch.value) params.search = filterSearch.value
  if (filterArtist.value) params.artist = filterArtist.value
  if (filterGenre.value) params.genre = filterGenre.value
  await store.fetchSongs(params)
}

onMounted(async () => {
  await Promise.all([store.fetchArtists(), store.fetchGenres()])
  await loadSongs()
})
</script>
