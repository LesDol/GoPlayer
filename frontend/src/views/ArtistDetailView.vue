<template>
  <q-page class="p-4 md:p-8 max-w-6xl mx-auto">
    <q-btn flat icon="arrow_back" label="Назад" color="white" class="mb-4" @click="$router.back()" />

    <q-inner-loading :showing="loading">
      <q-spinner-dots size="40px" color="white" />
    </q-inner-loading>

    <template v-if="artist">
      <div class="mb-8 fade-in">
        <div class="flex items-center gap-4">
          <q-avatar size="80px" color="grey-9" text-color="white" icon="person" />
          <div class="flex-1">
            <template v-if="!editing">
              <h1 class="text-3xl font-bold text-white">{{ artist.name }}</h1>
              <p class="text-neutral-400 mt-1">
                {{ artist.albums?.length || 0 }} альбомов · {{ artist.songs?.length || 0 }} песен
              </p>
            </template>
            <div v-else class="flex gap-2 items-center max-w-md">
              <q-input v-model="editName" label="Имя исполнителя" outlined dark class="flex-1" />
              <q-btn color="primary" label="Сохранить" unelevated :loading="saving" @click="saveEdit" />
              <q-btn flat label="Отмена" class="btn-secondary" @click="cancelEdit" />
            </div>
          </div>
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
            title="Удалить исполнителя?"
            :message="`Исполнитель «${artist.name}» и все связанные альбомы будут удалены.`"
            @confirm="deleteArtist"
          />
        </div>
      </div>

      <HorizontalSlider title="Альбомы">
        <AlbumCard v-for="album in artist.albums" :key="album.id" :album="album" />
      </HorizontalSlider>

      <section class="mt-8 fade-in">
        <h2 class="text-xl font-semibold text-white mb-4">Все песни</h2>
        <q-list bordered dark class="glass-card">
          <q-item
            v-for="song in artist.songs"
            :key="song.id"
            clickable
            class="hover:bg-white/5"
          >
            <q-item-section avatar>
              <CoverImage :src="song.cover_url" :alt="song.title" variant="song" size="sm" rounded="sm" />
            </q-item-section>
            <q-item-section>
              <router-link :to="`/songs/${song.id}`" class="text-white link-hover no-underline" @click.stop>
                {{ demoTitle(song.title) }}
              </router-link>
              <q-item-label caption>{{ song.genre_name }}</q-item-label>
            </q-item-section>
            <q-item-section side>
              <span class="text-neutral-500 text-sm">{{ formatDuration(song.duration) }}</span>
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
      </section>
    </template>
  </q-page>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useQuasar } from 'quasar'
import { useCatalogStore } from '@/stores/catalog'
import { usePlayerStore } from '@/stores/player'
import { formatDuration } from '@/utils/media'
import HorizontalSlider from '@/components/HorizontalSlider.vue'
import AlbumCard from '@/components/AlbumCard.vue'
import CoverImage from '@/components/CoverImage.vue'
import DeleteButton from '@/components/DeleteButton.vue'
import { demoTitle } from '@/utils/demo'

const props = defineProps({ id: { type: [String, Number], required: true } })

const router = useRouter()

const $q = useQuasar()
const store = useCatalogStore()
const player = usePlayerStore()
const artist = ref(null)
const loading = ref(true)
const editing = ref(false)
const editName = ref('')
const saving = ref(false)

function startEdit() {
  editName.value = artist.value.name
  editing.value = true
}

function cancelEdit() {
  editing.value = false
}

async function saveEdit() {
  if (!editName.value.trim()) return
  saving.value = true
  try {
    await store.updateArtist(props.id, { name: editName.value.trim() })
    artist.value = await store.fetchArtist(props.id)
    editing.value = false
    $q.notify({ type: 'positive', message: 'Исполнитель обновлён' })
  } catch {
    $q.notify({ type: 'negative', message: 'Не удалось сохранить' })
  } finally {
    saving.value = false
  }
}

async function deleteArtist() {
  try {
    await store.deleteArtist(props.id)
    $q.notify({ type: 'positive', message: 'Исполнитель удалён' })
    router.push('/artists')
  } catch {
    $q.notify({ type: 'negative', message: 'Не удалось удалить исполнителя' })
  }
}

onMounted(async () => {
  artist.value = await store.fetchArtist(props.id)
  loading.value = false
})
</script>
