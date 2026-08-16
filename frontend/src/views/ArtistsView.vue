<template>
  <q-page class="p-4 md:p-8 max-w-4xl mx-auto">
    <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6 fade-in">
      <div>
        <h1 class="text-2xl font-bold text-white">Исполнители</h1>
        <p class="text-neutral-400 text-sm mt-1">{{ store.artists.length }} в каталоге</p>
      </div>
      <q-btn color="primary" icon="add" label="Добавить" unelevated @click="showAdd = true" />
    </div>

    <div class="mb-6">
      <q-input
        v-model="filterSearch"
        label="Поиск по имени"
        outlined
        dense
        dark
        clearable
        class="max-w-xs"
        debounce="300"
        @update:model-value="loadArtists"
      >
        <template #prepend>
          <q-icon name="search" />
        </template>
      </q-input>
    </div>

    <q-list bordered dark class="glass-card">
      <q-item
        v-for="artist in store.artists"
        :key="artist.id"
        clickable
        class="hover:bg-white/5 transition-colors"
        :to="`/artists/${artist.id}`"
      >
        <q-item-section avatar>
          <q-avatar color="grey-9" text-color="white" icon="person" />
        </q-item-section>
        <q-item-section>
          <q-item-label class="font-medium text-white">{{ artist.name }}</q-item-label>
          <q-item-label caption>{{ artist.albums_count }} альбомов</q-item-label>
        </q-item-section>
        <q-item-section side>
          <q-icon name="chevron_right" color="grey-6" />
        </q-item-section>
      </q-item>
    </q-list>

    <q-dialog v-model="showAdd">
      <q-card style="min-width: 350px">
        <q-card-section>
          <div class="text-h6">Новый исполнитель</div>
        </q-card-section>
        <q-card-section>
          <q-input v-model="newName" label="Имя" outlined dark autofocus @keyup.enter="addArtist" />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat label="Отмена" class="btn-secondary q-mr-sm" v-close-popup />
          <q-btn color="primary" label="Создать" unelevated @click="addArtist" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useQuasar } from 'quasar'
import { useCatalogStore } from '@/stores/catalog'

const $q = useQuasar()
const store = useCatalogStore()
const showAdd = ref(false)
const newName = ref('')
const filterSearch = ref('')

async function loadArtists() {
  const params = {}
  if (filterSearch.value) params.search = filterSearch.value
  await store.fetchArtists(params)
}

async function addArtist() {
  if (!newName.value.trim()) return
  await store.createArtist(newName.value.trim())
  newName.value = ''
  showAdd.value = false
  $q.notify({ type: 'positive', message: 'Исполнитель добавлен' })
}

onMounted(() => loadArtists())
</script>
