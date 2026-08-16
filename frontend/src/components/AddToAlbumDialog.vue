<template>
  <q-dialog :model-value="modelValue" @update:model-value="$emit('update:modelValue', $event)">
    <q-card class="dialog-card" style="min-width: 420px; max-width: 90vw">
      <q-card-section>
        <div class="text-h6 text-white">Добавить в альбом</div>
        <p class="text-sm text-neutral-400 mt-1">Выберите существующий альбом или создайте новый</p>
      </q-card-section>

      <q-tabs v-model="tab" dense class="text-grey" active-color="amber" indicator-color="amber">
        <q-tab name="existing" label="Существующий" />
        <q-tab name="new" label="Создать новый" />
      </q-tabs>

      <q-tab-panels v-model="tab" animated>
        <q-tab-panel name="existing" class="q-gutter-md q-pt-md">
          <q-select
            v-model="albumId"
            :options="albumOptions"
            label="Альбом"
            outlined
            dark
            emit-value
            map-options
            use-input
            input-debounce="200"
            @filter="filterAlbums"
            :loading="loadingAlbums"
          />
        </q-tab-panel>

        <q-tab-panel name="new" class="q-gutter-md q-pt-md">
          <q-input v-model="newAlbum.title" label="Название альбома" outlined dark />
          <q-select
            v-model="newAlbum.artist_id"
            :options="artistOptions"
            label="Исполнитель"
            outlined
            dark
            emit-value
            map-options
          />
          <YearPicker v-model="newAlbum.release_year" label="Год выпуска" />
          <q-select
            v-model="newAlbum.genre_id"
            :options="genreOptions"
            label="Жанр"
            outlined
            dark
            clearable
            emit-value
            map-options
          />
        </q-tab-panel>
      </q-tab-panels>

      <q-card-actions align="right" class="q-pa-md q-pt-none">
        <q-btn flat label="Отмена" class="btn-secondary q-mr-sm" v-close-popup />
        <q-btn
          color="primary"
          label="Добавить"
          unelevated
          :loading="saving"
          :disable="!canSubmit"
          @click="submit"
        />
      </q-card-actions>
    </q-card>
  </q-dialog>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useQuasar } from 'quasar'
import { useCatalogStore } from '@/stores/catalog'
import YearPicker from './YearPicker.vue'

const props = defineProps({
  modelValue: Boolean,
  songId: { type: [String, Number], required: true },
})
const emit = defineEmits(['update:modelValue', 'added'])

const $q = useQuasar()
const store = useCatalogStore()
const tab = ref('existing')
const albumId = ref(null)
const saving = ref(false)
const loadingAlbums = ref(false)
const filteredAlbums = ref([])

const newAlbum = ref({
  title: '',
  artist_id: null,
  release_year: new Date().getFullYear(),
  genre_id: null,
})

const albumOptions = computed(() =>
  filteredAlbums.value.map((a) => ({
    label: `${a.artist_name} — ${a.title}${a.release_year ? ` (${a.release_year})` : ''}`,
    value: a.id,
  })),
)

const artistOptions = computed(() =>
  store.artists.map((a) => ({ label: a.name, value: a.id })),
)

const genreOptions = computed(() =>
  store.genres.map((g) => ({ label: g.name, value: g.id })),
)

const canSubmit = computed(() => {
  if (tab.value === 'existing') return !!albumId.value
  return !!(newAlbum.value.title.trim() && newAlbum.value.artist_id)
})

watch(() => props.modelValue, async (open) => {
  if (open) {
    loadingAlbums.value = true
    tab.value = 'existing'
    albumId.value = null
    newAlbum.value = {
      title: '',
      artist_id: store.artists[0]?.id ?? null,
      release_year: new Date().getFullYear(),
      genre_id: null,
    }
    await Promise.all([store.fetchAlbums(), store.fetchArtists(), store.fetchGenres()])
    filteredAlbums.value = [...store.albums]
    loadingAlbums.value = false
  }
})

function filterAlbums(val, update) {
  update(() => {
    if (!val) {
      filteredAlbums.value = [...store.albums]
      return
    }
    const needle = val.toLowerCase()
    filteredAlbums.value = store.albums.filter(
      (a) =>
        a.title.toLowerCase().includes(needle) ||
        a.artist_name?.toLowerCase().includes(needle),
    )
  })
}

async function submit() {
  saving.value = true
  try {
    let targetAlbumId = albumId.value

    if (tab.value === 'new') {
      const created = await store.createAlbum({
        title: newAlbum.value.title.trim(),
        artist_id: newAlbum.value.artist_id,
        release_year: newAlbum.value.release_year,
        genre_id: newAlbum.value.genre_id,
      })
      targetAlbumId = created.id
    }

    const data = await store.addSongToAlbum(props.songId, {
      album_id: targetAlbumId,
    })
    emit('added', data)
    emit('update:modelValue', false)
    $q.notify({ type: 'positive', message: 'Песня добавлена в альбом', icon: 'album' })
  } catch (e) {
    const msg = e.response?.data?.error || 'Не удалось добавить в альбом'
    $q.notify({ type: 'negative', message: msg })
  } finally {
    saving.value = false
  }
}
</script>
