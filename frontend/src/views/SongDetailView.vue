<template>
  <q-page class="p-4 md:p-8">
    <q-btn flat icon="arrow_back" label="Назад" class="btn-secondary mb-4" @click="$router.back()" />

    <q-inner-loading :showing="loading">
      <q-spinner-dots size="40px" color="amber" />
    </q-inner-loading>

    <div v-if="song" class="max-w-6xl mx-auto flex flex-col lg:flex-row gap-8">
      <div class="flex-1 fade-in">
        <div class="flex gap-6 mb-6">
          <div class="w-44 flex-shrink-0">
            <CoverImage :src="song.cover_url" :alt="song.title" variant="song" rounded="lg" />
          </div>
          <div class="flex-1">
            <template v-if="!editing">
              <h1 class="text-3xl font-bold text-white">{{ demoTitle(song.title) }}</h1>
              <router-link
                v-if="song.artist"
                :to="`/artists/${song.artist}`"
                class="link-accent text-lg mt-1 inline-block"
              >
                {{ song.artist_name }}
              </router-link>
              <div class="flex flex-wrap gap-2 mt-3 items-center">
                <span v-if="song.genre_name" class="genre-badge">{{ song.genre_name }}</span>
                <q-badge color="grey-9" text-color="grey-4" :label="formatDuration(song.duration)" />
              </div>
            </template>

            <div v-else class="q-gutter-md max-w-md">
              <q-input v-model="editForm.title" label="Название" outlined dark />
              <q-select
                v-model="editForm.artist"
                :options="artistOptions"
                label="Исполнитель"
                outlined
                dark
                emit-value
                map-options
                clearable
              />
              <q-select
                v-model="editForm.genre"
                :options="genreOptions"
                label="Жанр"
                outlined
                dark
                emit-value
                map-options
                clearable
              />
            </div>

            <div v-if="isCurrentTrack && song.has_audio" class="glass-card p-4 mt-4">
              <SeekBar
                :progress="player.progress"
                :duration="player.duration"
                @seek="seek"
              />
            </div>

            <div class="flex flex-wrap gap-2 mt-4">
              <q-btn
                v-if="!editing && song.has_audio"
                color="primary"
                :icon="isCurrentTrack && player.isPlaying ? 'pause' : 'play_arrow'"
                :label="isCurrentTrack && player.isPlaying ? 'Пауза' : 'Слушать'"
                unelevated
                @click="togglePlay"
              />
              <q-btn
                v-if="!editing"
                outline
                icon="playlist_add"
                label="В альбом"
                class="btn-outline-accent"
                @click="showAddToAlbum = true"
              />
              <q-btn
                v-if="!editing"
                flat
                icon="edit"
                label="Редактировать"
                class="btn-secondary"
                @click="startEdit"
              />
              <DeleteButton
                v-if="!editing"
                title="Удалить песню?"
                :message="`Песня «${demoTitle(song.title)}» будет удалена из каталога.`"
                @confirm="deleteSong"
              />
              <template v-if="editing">
                <q-btn color="primary" label="Сохранить" unelevated :loading="saving" @click="saveEdit" />
                <q-btn flat label="Отмена" class="btn-secondary" @click="cancelEdit" />
              </template>
            </div>
          </div>
        </div>

        <div v-if="primaryAlbum" class="glass-card p-4">
          <div class="text-sm text-neutral-400 mb-1">Из альбома</div>
          <router-link :to="`/albums/${primaryAlbum.album_id}`" class="link-accent font-medium text-lg">
            {{ primaryAlbum.album_title }}
          </router-link>
          <div class="text-sm text-neutral-400 mt-1">
            <router-link :to="`/artists/${primaryAlbum.artist_id}`" class="link-hover">
              {{ primaryAlbum.artist_name }}
            </router-link>
            <span v-if="primaryAlbum.release_year"> · {{ primaryAlbum.release_year }}</span>
          </div>
        </div>
      </div>

      <aside class="w-full lg:w-80 flex-shrink-0 fade-in">
        <div class="glass-card p-4 sticky top-20">
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-lg font-semibold text-white">В альбомах</h3>
            <q-btn flat dense round icon="add" color="amber" @click="showAddToAlbum = true">
              <q-tooltip>Добавить в альбом</q-tooltip>
            </q-btn>
          </div>
          <div v-if="song.album_appearances?.length" class="space-y-3">
            <div
              v-for="app in song.album_appearances"
              :key="`${app.album_id}-${app.track_number}`"
              class="flex items-center gap-3 p-2 rounded-xl hover:bg-white/5 transition-colors"
            >
              <CoverImage :src="app.cover_url" :alt="app.album_title" variant="album" size="sm" rounded="sm" class="w-12 h-12" />
              <div class="min-w-0 flex-1">
                <router-link :to="`/albums/${app.album_id}`" class="text-sm text-white link-hover block truncate font-medium">
                  {{ app.album_title }}
                </router-link>
                <router-link :to="`/artists/${app.artist_id}`" class="text-xs link-accent">
                  {{ app.artist_name }}
                </router-link>
                <div class="text-xs text-neutral-500">Трек #{{ app.track_number }}</div>
              </div>
            </div>
          </div>
          <div v-else class="text-center py-4">
            <p class="text-neutral-500 text-sm mb-3">Не входит ни в один альбом</p>
            <q-btn
              color="primary"
              icon="playlist_add"
              label="Добавить"
              unelevated
              size="sm"
              @click="showAddToAlbum = true"
            />
          </div>
        </div>
      </aside>
    </div>

    <AddToAlbumDialog
      v-model="showAddToAlbum"
      :song-id="id"
      @added="onAddedToAlbum"
    />
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useQuasar } from 'quasar'
import { useCatalogStore } from '@/stores/catalog'
import { usePlayerStore } from '@/stores/player'
import { formatDuration } from '@/utils/media'
import CoverImage from '@/components/CoverImage.vue'
import AddToAlbumDialog from '@/components/AddToAlbumDialog.vue'
import DeleteButton from '@/components/DeleteButton.vue'
import SeekBar from '@/components/SeekBar.vue'
import { demoTitle } from '@/utils/demo'

const props = defineProps({ id: { type: [String, Number], required: true } })

const router = useRouter()
const $q = useQuasar()
const store = useCatalogStore()
const player = usePlayerStore()
const song = ref(null)
const loading = ref(true)
const showAddToAlbum = ref(false)
const editing = ref(false)
const saving = ref(false)
const editForm = ref({ title: '', artist: null, genre: null })

const primaryAlbum = computed(() => song.value?.album_appearances?.[0] || null)
const isCurrentTrack = computed(() => player.currentTrack?.id === song.value?.id)

const artistOptions = computed(() =>
  store.artists.map((a) => ({ label: a.name, value: a.id })),
)
const genreOptions = computed(() =>
  store.genres.map((g) => ({ label: g.name, value: g.id })),
)

async function loadSong() {
  song.value = await store.fetchSong(props.id)
}

function onAddedToAlbum(data) {
  song.value = data
}

function startEdit() {
  editForm.value = {
    title: song.value.title,
    artist: song.value.artist,
    genre: song.value.genre,
  }
  editing.value = true
}

function cancelEdit() {
  editing.value = false
}

function togglePlay() {
  if (isCurrentTrack.value) {
    player.togglePlay()
  } else {
    player.playTrack(song.value)
  }
}

function seek(val) {
  if (isCurrentTrack.value) player.seekTo(val)
}

async function saveEdit() {
  if (!editForm.value.title.trim()) {
    $q.notify({ type: 'warning', message: 'Укажите название песни' })
    return
  }
  saving.value = true
  try {
    await store.updateSong(props.id, {
      title: editForm.value.title.trim(),
      artist: editForm.value.artist,
      genre: editForm.value.genre,
    })
    song.value = await store.fetchSong(props.id)
    editing.value = false
    $q.notify({ type: 'positive', message: 'Песня обновлена' })
  } catch {
    $q.notify({ type: 'negative', message: 'Не удалось сохранить изменения' })
  } finally {
    saving.value = false
  }
}

async function deleteSong() {
  try {
    if (isCurrentTrack.value) player.stop()
    await store.deleteSong(props.id)
    $q.notify({ type: 'positive', message: 'Песня удалена' })
    router.push('/songs')
  } catch {
    $q.notify({ type: 'negative', message: 'Не удалось удалить песню' })
  }
}

onMounted(async () => {
  await Promise.all([store.fetchArtists(), store.fetchGenres()])
  await loadSong()
  loading.value = false
})
</script>
