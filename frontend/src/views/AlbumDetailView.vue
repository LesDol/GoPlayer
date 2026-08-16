<template>
  <q-page class="p-4 md:p-8 max-w-4xl mx-auto">
    <q-btn flat icon="arrow_back" label="Назад" color="white" class="mb-4" @click="$router.back()" />

    <q-inner-loading :showing="loading">
      <q-spinner-dots size="40px" color="white" />
    </q-inner-loading>

    <template v-if="album">
      <div class="flex flex-col sm:flex-row gap-6 mb-8 fade-in">
        <div class="w-48 sm:w-56 flex-shrink-0">
          <CoverImage :src="album.cover_url" :alt="album.title" variant="album" rounded="lg" />
        </div>
        <div class="flex-1">
          <h1 class="text-3xl font-bold text-white">{{ album.title }}</h1>
          <router-link
            :to="`/artists/${album.artist?.id || album.artist_id}`"
            class="text-neutral-300 link-hover text-lg mt-1 inline-block"
          >
            {{ album.artist_name }}
          </router-link>
          <div class="flex flex-wrap gap-2 mt-3">
            <q-badge v-if="album.release_year" color="grey-9" :label="album.release_year" />
            <q-badge v-if="album.genre_name" color="grey-8" :label="album.genre_name" />
            <q-badge color="grey-9" :label="`${album.tracks?.length || 0} треков`" />
          </div>
          <div class="flex flex-wrap gap-2 mt-4">
            <q-btn
              v-if="playableTracks.length"
              color="primary"
              icon="play_arrow"
              label="Слушать альбом"
              unelevated
              @click="playAlbum(0)"
            />
            <q-btn
              outline
              icon="playlist_add"
              label="Добавить песню"
              class="btn-outline-accent"
              @click="showAddTrack = true"
            />
            <q-btn
              flat
              icon="edit"
              label="Редактировать"
              class="btn-secondary"
              @click="showEdit = true"
            />
            <DeleteButton
              title="Удалить альбом?"
              :message="`Альбом «${album.title}» будет удалён из каталога. Песни останутся в библиотеке.`"
              @confirm="deleteAlbum"
            />
          </div>
        </div>
      </div>

      <div class="flex items-center justify-between mb-4">
        <h2 class="text-lg font-semibold text-white">Треклист</h2>
        <span class="text-sm text-neutral-500">Песни добавляются в конец автоматически</span>
      </div>

      <q-list v-if="album.tracks?.length" bordered dark class="glass-card">
        <q-item
          v-for="track in album.tracks"
          :key="track.id"
          clickable
          class="hover:bg-white/5 transition-colors group"
          @click="playTrack(track.song)"
        >
          <q-item-section avatar>
            <q-avatar color="grey-9" text-color="amber" size="36px" font-size="13px">
              {{ track.track_number }}
            </q-avatar>
          </q-item-section>
          <q-item-section avatar>
            <CoverImage
              :src="track.song.cover_url"
              :alt="track.song.title"
              variant="song"
              size="sm"
              rounded="sm"
            />
          </q-item-section>
          <q-item-section>
            <router-link
              :to="`/songs/${track.song.id}`"
              class="text-white link-hover"
              @click.stop
            >
              {{ demoTitle(track.song.title) }}
            </router-link>
            <q-item-label caption>{{ track.song.artist_name }}</q-item-label>
          </q-item-section>
          <q-item-section side>
            <div class="flex items-center gap-1">
              <span class="text-neutral-500 text-sm">{{ formatDuration(track.song.duration) }}</span>
              <q-btn
                v-if="track.song.has_audio"
                flat
                round
                dense
                icon="play_arrow"
                color="amber"
                @click.stop="playTrack(track.song)"
              />
              <q-btn
                flat
                round
                dense
                icon="remove_circle_outline"
                color="negative"
                class="opacity-60 group-hover:opacity-100"
                @click.stop="removeTrack(track)"
              >
                <q-tooltip>Убрать из альбома</q-tooltip>
              </q-btn>
            </div>
          </q-item-section>
        </q-item>
      </q-list>

      <div v-else class="glass-card p-8 text-center">
        <q-icon name="library_music" size="48px" color="grey-7" />
        <p class="text-neutral-400 mt-3 mb-4">В альбоме пока нет песен</p>
        <q-btn color="primary" icon="playlist_add" label="Добавить первую песню" unelevated @click="showAddTrack = true" />
      </div>
    </template>

    <AlbumFormDialog v-model="showEdit" :album="album" @updated="onUpdated" />
    <AddTrackToAlbumDialog
      v-model="showAddTrack"
      :album-id="id"
      :existing-song-ids="existingSongIds"
      @added="onTrackAdded"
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
import AlbumFormDialog from '@/components/AlbumFormDialog.vue'
import AddTrackToAlbumDialog from '@/components/AddTrackToAlbumDialog.vue'
import DeleteButton from '@/components/DeleteButton.vue'
import { demoTitle } from '@/utils/demo'

const props = defineProps({ id: { type: [String, Number], required: true } })

const router = useRouter()
const $q = useQuasar()
const store = useCatalogStore()
const player = usePlayerStore()
const album = ref(null)
const loading = ref(true)
const showEdit = ref(false)
const showAddTrack = ref(false)

const playableTracks = computed(() =>
  album.value?.tracks?.map((t) => t.song).filter((s) => s.has_audio) || [],
)

const existingSongIds = computed(() =>
  album.value?.tracks?.map((t) => t.song.id) || [],
)

function playTrack(song) {
  if (!song.has_audio) return
  const tracks = playableTracks.value
  const idx = tracks.findIndex((s) => s.id === song.id)
  player.playQueue(tracks, idx >= 0 ? idx : 0)
}

function playAlbum(startIndex) {
  if (playableTracks.value.length) {
    player.playQueue(playableTracks.value, startIndex)
  }
}

async function onUpdated() {
  album.value = await store.fetchAlbum(props.id)
}

async function onTrackAdded(data) {
  album.value = data
}

async function removeTrack(track) {
  $q.dialog({
    title: 'Убрать из альбома?',
    message: `Песня «${track.song.title}» будет удалена из треклиста, но останется в каталоге.`,
    cancel: { label: 'Отмена', flat: true, color: 'white' },
    ok: { label: 'Убрать', color: 'negative', unelevated: true },
  }).onOk(async () => {
    try {
      album.value = await store.removeTrackFromAlbum(props.id, { track_id: track.id })
      $q.notify({ type: 'positive', message: 'Песня убрана из альбома' })
    } catch {
      $q.notify({ type: 'negative', message: 'Не удалось убрать песню' })
    }
  })
}

async function deleteAlbum() {
  try {
    await store.deleteAlbum(props.id)
    $q.notify({ type: 'positive', message: 'Альбом удалён' })
    router.push('/albums')
  } catch {
    $q.notify({ type: 'negative', message: 'Не удалось удалить альбом' })
  }
}

onMounted(async () => {
  album.value = await store.fetchAlbum(props.id)
  loading.value = false
})
</script>
