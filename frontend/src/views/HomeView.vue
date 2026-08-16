<template>
  <q-page class="p-4 md:p-8 max-w-6xl mx-auto">
    <div class="mb-8 fade-in">
      <h1 class="text-3xl font-bold text-white">Добро пожаловать</h1>
      <p class="text-neutral-400 mt-2">Ваша музыкальная коллекция</p>
    </div>

    <div class="flex flex-wrap gap-3 mb-8 fade-in">
      <q-btn color="primary" icon="upload" label="Загрузить песню" unelevated @click="showUpload = true" />
      <q-btn icon="add" label="Создать каталог" class="btn-outline-accent" @click="openCatalogDialog()" />
      <q-btn icon="album" label="Создать альбом" class="btn-outline-accent" @click="showAlbum = true" />
    </div>

    <q-inner-loading :showing="store.loading">
      <q-spinner-dots size="40px" color="amber" />
    </q-inner-loading>

    <template v-if="data">
      <section
        v-for="catalog in data.catalogs"
        :key="`cat-${catalog.id}`"
        class="mb-10 fade-in"
      >
        <div class="flex items-end justify-between mb-4 px-1 gap-3">
          <div class="min-w-0">
            <h2 class="text-xl font-semibold text-white">{{ catalog.title }}</h2>
            <p v-if="catalog.description" class="text-sm text-neutral-400 mt-0.5">{{ catalog.description }}</p>
          </div>
          <div class="flex items-center gap-1 flex-shrink-0">
            <q-btn flat round dense icon="edit" color="amber" @click="openCatalogDialog(catalog)">
              <q-tooltip>Редактировать</q-tooltip>
            </q-btn>
            <q-btn flat round dense icon="delete" color="negative" @click="deleteCatalog(catalog)">
              <q-tooltip>Удалить</q-tooltip>
            </q-btn>
          </div>
        </div>
        <div class="flex gap-4 overflow-x-auto slider-scroll pb-2 -mx-1 px-1">
          <AlbumCard v-for="album in catalog.albums" :key="album.id" :album="album" />
        </div>
      </section>

      <HorizontalSlider
        v-for="section in data.genre_sections"
        :key="`genre-${section.genre_id}`"
        :title="section.genre_name"
        subtitle="По жанру"
        link-to="/albums"
      >
        <AlbumCard v-for="album in section.albums" :key="album.id" :album="album" />
      </HorizontalSlider>

      <HorizontalSlider title="Недавно добавленные" link-to="/albums">
        <AlbumCard v-for="album in data.recent_albums" :key="album.id" :album="album" />
      </HorizontalSlider>
    </template>

    <UploadSongDialog v-model="showUpload" @uploaded="reload" />
    <CatalogFormDialog
      v-model="showCatalog"
      :catalog="editingCatalog"
      @created="reload"
      @updated="reload"
    />
    <AlbumFormDialog v-model="showAlbum" @created="reload" />
  </q-page>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useQuasar } from 'quasar'
import { useCatalogStore } from '@/stores/catalog'
import HorizontalSlider from '@/components/HorizontalSlider.vue'
import AlbumCard from '@/components/AlbumCard.vue'
import UploadSongDialog from '@/components/UploadSongDialog.vue'
import CatalogFormDialog from '@/components/CatalogFormDialog.vue'
import AlbumFormDialog from '@/components/AlbumFormDialog.vue'

const $q = useQuasar()
const store = useCatalogStore()
const showUpload = ref(false)
const showCatalog = ref(false)
const showAlbum = ref(false)
const editingCatalog = ref(null)

const data = computed(() => store.homeData)

function openCatalogDialog(catalog = null) {
  editingCatalog.value = catalog
  showCatalog.value = true
}

async function deleteCatalog(catalog) {
  $q.dialog({
    title: 'Удалить каталог?',
    message: `Каталог «${catalog.title}» будет удалён. Альбомы останутся в библиотеке.`,
    cancel: { label: 'Отмена', flat: true, color: 'white' },
    ok: { label: 'Удалить', color: 'negative', unelevated: true },
  }).onOk(async () => {
    try {
      await store.deleteCatalog(catalog.id)
      await reload()
      $q.notify({ type: 'positive', message: 'Каталог удалён' })
    } catch {
      $q.notify({ type: 'negative', message: 'Не удалось удалить каталог' })
    }
  })
}

async function reload() {
  await store.fetchHome()
}

onMounted(reload)
</script>
