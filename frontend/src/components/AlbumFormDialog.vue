<template>
  <q-dialog :model-value="modelValue" @update:model-value="$emit('update:modelValue', $event)">
    <q-card style="min-width: 420px; max-width: 90vw">
      <q-card-section>
        <div class="text-h6">{{ isEdit ? 'Редактировать альбом' : 'Новый альбом' }}</div>
      </q-card-section>

      <q-card-section class="q-gutter-md">
        <q-input v-model="form.title" label="Название альбома" outlined dense dark />
        <q-select
          v-model="form.artist_id"
          :options="artistOptions"
          label="Исполнитель"
          outlined
          dense
          dark
          emit-value
          map-options
        />
        <YearPicker v-model="form.release_year" label="Год выпуска" dense />
        <q-select
          v-model="form.genre_id"
          :options="genreOptions"
          label="Жанр"
          outlined
          dense
          dark
          clearable
          emit-value
          map-options
        />

        <div v-if="!isEdit">
          <div class="text-sm font-medium text-neutral-400 mb-2">Треки</div>
          <div
            v-for="(track, idx) in form.tracks"
            :key="idx"
            class="flex gap-2 mb-2 items-center"
          >
            <q-input
              v-model="track.song_title"
              label="Название песни"
              outlined
              dense
              dark
              class="flex-1"
            />
            <q-btn flat round dense icon="remove" color="negative" @click="form.tracks.splice(idx, 1)" />
          </div>
          <q-btn flat dense icon="add" label="Добавить трек" color="primary" @click="addTrack" />
        </div>
      </q-card-section>

      <q-card-actions align="right">
        <q-btn flat label="Отмена" class="btn-secondary q-mr-sm" v-close-popup />
        <q-btn
          color="primary"
          :label="isEdit ? 'Сохранить' : 'Создать'"
          unelevated
          :loading="saving"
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
  album: { type: Object, default: null },
})
const emit = defineEmits(['update:modelValue', 'created', 'updated'])

const $q = useQuasar()
const store = useCatalogStore()
const saving = ref(false)

const isEdit = computed(() => !!props.album)

const form = ref({
  title: '',
  artist_id: null,
  release_year: new Date().getFullYear(),
  genre_id: null,
  tracks: [{ song_title: '' }],
})

const artistOptions = computed(() =>
  store.artists.map((a) => ({ label: a.name, value: a.id })),
)
const genreOptions = computed(() =>
  store.genres.map((g) => ({ label: g.name, value: g.id })),
)

watch(() => props.modelValue, async (open) => {
  if (open) {
    await Promise.all([store.fetchArtists(), store.fetchGenres()])
    if (props.album) {
      form.value = {
        title: props.album.title,
        artist_id: props.album.artist?.id || props.album.artist_id,
        release_year: props.album.release_year || new Date().getFullYear(),
        genre_id: props.album.genre || props.album.genre_id || null,
        tracks: [{ song_title: '' }],
      }
    } else {
      form.value = {
        title: '',
        artist_id: store.artists[0]?.id ?? null,
        release_year: new Date().getFullYear(),
        genre_id: null,
        tracks: [{ song_title: '' }],
      }
    }
  }
})

function addTrack() {
  form.value.tracks.push({ song_title: '' })
}

async function submit() {
  if (!form.value.title || !form.value.artist_id) {
    $q.notify({ type: 'warning', message: 'Заполните название и исполнителя' })
    return
  }

  saving.value = true
  try {
    const payload = {
      title: form.value.title,
      artist_id: form.value.artist_id,
      release_year: form.value.release_year,
      genre_id: form.value.genre_id,
    }

    if (isEdit.value) {
      const data = await store.updateAlbum(props.album.id, payload)
      emit('updated', data)
      $q.notify({ type: 'positive', message: 'Альбом обновлён' })
    } else {
      payload.tracks_data = form.value.tracks
        .filter((t) => t.song_title.trim())
        .map((t, idx) => ({ track_number: idx + 1, song_title: t.song_title.trim() }))
      await store.createAlbum(payload)
      emit('created')
      $q.notify({ type: 'positive', message: 'Альбом создан' })
    }
    emit('update:modelValue', false)
  } catch {
    $q.notify({ type: 'negative', message: 'Ошибка при сохранении альбома' })
  } finally {
    saving.value = false
  }
}
</script>
