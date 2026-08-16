<template>
  <q-dialog :model-value="modelValue" @update:model-value="$emit('update:modelValue', $event)">
    <q-card style="min-width: 420px; max-width: 90vw">
      <q-card-section>
        <div class="text-h6 text-white">Добавить песню в альбом</div>
        <p class="text-sm text-neutral-400 mt-1">Выберите песню из каталога — она добавится в конец треклиста</p>
      </q-card-section>

      <q-card-section>
        <q-select
          v-model="songId"
          :options="songOptions"
          label="Песня"
          outlined
          dark
          emit-value
          map-options
          use-input
          input-debounce="200"
          :loading="loading"
          @filter="filterSongs"
        />
      </q-card-section>

      <q-card-actions align="right" class="q-pa-md q-pt-none">
        <q-btn flat label="Отмена" class="btn-secondary q-mr-sm" v-close-popup />
        <q-btn
          color="primary"
          label="Добавить"
          unelevated
          :loading="saving"
          :disable="!songId"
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

const props = defineProps({
  modelValue: Boolean,
  albumId: { type: [String, Number], required: true },
  existingSongIds: { type: Array, default: () => [] },
})
const emit = defineEmits(['update:modelValue', 'added'])

const $q = useQuasar()
const store = useCatalogStore()
const songId = ref(null)
const saving = ref(false)
const loading = ref(false)
const filteredSongs = ref([])

const availableSongs = computed(() =>
  store.songs.filter((s) => !props.existingSongIds.includes(s.id)),
)

const songOptions = computed(() =>
  filteredSongs.value.map((s) => ({
    label: s.artist_name ? `${s.artist_name} — ${s.title}` : s.title,
    value: s.id,
  })),
)

watch(() => props.modelValue, async (open) => {
  if (open) {
    loading.value = true
    songId.value = null
    await store.fetchSongs()
    filteredSongs.value = [...availableSongs.value]
    loading.value = false
  }
})

function filterSongs(val, update) {
  update(() => {
    if (!val) {
      filteredSongs.value = [...availableSongs.value]
      return
    }
    const needle = val.toLowerCase()
    filteredSongs.value = availableSongs.value.filter(
      (s) =>
        s.title.toLowerCase().includes(needle) ||
        s.artist_name?.toLowerCase().includes(needle),
    )
  })
}

async function submit() {
  saving.value = true
  try {
    const data = await store.addTrackToAlbum(props.albumId, songId.value)
    emit('added', data)
    emit('update:modelValue', false)
    $q.notify({ type: 'positive', message: 'Песня добавлена в альбом' })
  } catch (e) {
    const msg = e.response?.data?.error || 'Не удалось добавить песню'
    $q.notify({ type: 'negative', message: msg })
  } finally {
    saving.value = false
  }
}
</script>
