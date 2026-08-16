<template>
  <q-dialog :model-value="modelValue" @update:model-value="$emit('update:modelValue', $event)">
    <q-card style="min-width: 420px; max-width: 90vw">
      <q-card-section>
        <div class="text-h6 text-white">{{ isEdit ? 'Редактировать каталог' : 'Новый каталог' }}</div>
      </q-card-section>

      <q-card-section class="q-gutter-md">
        <q-input v-model="form.title" label="Название" outlined dense dark />
        <q-input v-model="form.description" label="Описание" outlined dense dark type="textarea" />
        <q-select
          v-model="form.genre_id"
          :options="genreOptions"
          label="Жанр (опционально)"
          outlined
          dense
          dark
          clearable
          emit-value
          map-options
        />
        <q-select
          v-model="form.album_ids"
          :options="albumOptions"
          label="Альбомы"
          outlined
          dense
          dark
          multiple
          use-chips
          emit-value
          map-options
          use-input
          input-debounce="200"
          @filter="filterAlbums"
        />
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

const props = defineProps({
  modelValue: Boolean,
  catalog: { type: Object, default: null },
})
const emit = defineEmits(['update:modelValue', 'created', 'updated'])

const $q = useQuasar()
const store = useCatalogStore()
const saving = ref(false)
const filteredAlbums = ref([])

const isEdit = computed(() => !!props.catalog)

const form = ref({ title: '', description: '', genre_id: null, album_ids: [] })

const genreOptions = computed(() =>
  store.genres.map((g) => ({ label: g.name, value: g.id })),
)
const albumOptions = computed(() =>
  filteredAlbums.value.map((a) => ({
    label: `${a.artist_name} — ${a.title}`,
    value: a.id,
  })),
)

watch(() => props.modelValue, async (open) => {
  if (open) {
    await Promise.all([store.fetchGenres(), store.fetchAlbums()])
    filteredAlbums.value = [...store.albums]
    if (props.catalog) {
      form.value = {
        title: props.catalog.title,
        description: props.catalog.description || '',
        genre_id: props.catalog.genre || props.catalog.genre_id || null,
        album_ids: props.catalog.albums?.map((a) => a.id) || [],
      }
    } else {
      form.value = { title: '', description: '', genre_id: null, album_ids: [] }
    }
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
  if (!form.value.title.trim()) return
  saving.value = true
  try {
    const payload = {
      title: form.value.title.trim(),
      description: form.value.description,
      genre_id: form.value.genre_id,
      album_ids: form.value.album_ids,
    }
    if (isEdit.value) {
      const data = await store.updateCatalog(props.catalog.id, payload)
      emit('updated', data)
      $q.notify({ type: 'positive', message: 'Каталог обновлён' })
    } else {
      await store.createCatalog(payload)
      emit('created')
      $q.notify({ type: 'positive', message: 'Каталог создан' })
    }
    emit('update:modelValue', false)
  } catch {
    $q.notify({ type: 'negative', message: 'Ошибка сохранения каталога' })
  } finally {
    saving.value = false
  }
}
</script>
