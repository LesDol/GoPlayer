<template>
  <q-dialog :model-value="modelValue" @update:model-value="$emit('update:modelValue', $event)">
    <q-card class="dialog-card" style="min-width: 420px; max-width: 90vw">
      <q-card-section>
        <div class="text-h6 text-white">Загрузить песню</div>
        <p class="text-sm text-neutral-400 mt-1">
          Теги из файла + MusicBrainz для жанра, если в файле нет данных
        </p>
      </q-card-section>

      <q-card-section class="q-gutter-md">
        <q-file
          v-model="file"
          label="Аудиофайл"
          outlined
          dark
          accept="audio/*"
          class="upload-file-field"
          @update:model-value="onFileSelect"
        >
          <template #prepend><q-icon name="upload_file" color="amber" /></template>
        </q-file>

        <q-input v-model="meta.title" label="Название" outlined dense dark />
        <q-input v-model="meta.artist" label="Исполнитель" outlined dense dark />
        <q-input v-model="meta.album" label="Альбом" outlined dense dark />
        <div class="flex gap-3">
          <YearPicker v-model="meta.year" label="Год" dense class="flex-1" />
          <q-input v-model="meta.genre" label="Жанр" outlined dense dark class="flex-1" />
        </div>
      </q-card-section>

      <q-card-actions align="right" class="q-pa-md q-pt-none">
        <q-btn flat label="Отмена" class="btn-secondary q-mr-sm" v-close-popup />
        <q-btn
          color="primary"
          label="Загрузить"
          unelevated
          :loading="uploading"
          :disable="!file"
          @click="submit"
        />
      </q-card-actions>
    </q-card>
  </q-dialog>
</template>

<script setup>
import { ref } from 'vue'
import { useQuasar } from 'quasar'
import { useCatalogStore } from '@/stores/catalog'
import YearPicker from './YearPicker.vue'

defineProps({ modelValue: Boolean })
const emit = defineEmits(['update:modelValue', 'uploaded'])

const $q = useQuasar()
const store = useCatalogStore()
const file = ref(null)
const uploading = ref(false)
const meta = ref({ title: '', artist: '', album: '', year: null, genre: '' })

function onFileSelect(f) {
  if (f && !meta.value.title) {
    meta.value.title = f.name.replace(/\.[^.]+$/, '')
  }
}

async function submit() {
  if (!file.value) return
  uploading.value = true
  try {
    const song = await store.uploadSong(file.value, meta.value)
    emit('uploaded', song)
    emit('update:modelValue', false)
    file.value = null
    meta.value = { title: '', artist: '', album: '', year: null, genre: '' }
    $q.notify({ type: 'positive', message: 'Песня загружена', icon: 'music_note' })
  } catch {
    $q.notify({ type: 'negative', message: 'Ошибка загрузки' })
  } finally {
    uploading.value = false
  }
}
</script>
