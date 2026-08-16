<template>
  <q-layout view="lHh Lpr lFf" class="min-h-screen">
    <q-header elevated>
      <q-toolbar class="px-4">
        <router-link to="/" class="flex items-center gap-2 no-underline hover:opacity-90 transition-opacity">
          <q-icon name="album" size="sm" color="amber" />
          <span class="font-bold tracking-tight text-lg logo-text">GoPlayer</span>
        </router-link>

        <q-space />

        <q-tabs
          v-model="tab"
          inline-label
          active-color="amber"
          indicator-color="amber"
          class="text-neutral-400 header-tabs"
        >
          <q-route-tab name="home" icon="home" label="Главная" to="/" exact />
          <q-route-tab name="albums" icon="library_music" label="Альбомы" to="/albums" />
          <q-route-tab name="artists" icon="person" label="Исполнители" to="/artists" />
          <q-route-tab name="songs" icon="music_note" label="Песни" to="/songs" />
        </q-tabs>

        <q-space />

        <q-btn flat round icon="upload" color="amber" @click="showUpload = true">
          <q-tooltip>Загрузить песню</q-tooltip>
        </q-btn>
      </q-toolbar>
    </q-header>

    <q-page-container :class="{ 'pb-32': player.hasTrack }">
      <router-view v-slot="{ Component }">
        <transition name="page">
          <component :is="Component" :key="route.path" />
        </transition>
      </router-view>
    </q-page-container>

    <AudioPlayer />
    <UploadSongDialog v-model="showUpload" @uploaded="onUploaded" />
  </q-layout>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { usePlayerStore } from '@/stores/player'
import AudioPlayer from '@/components/AudioPlayer.vue'
import UploadSongDialog from '@/components/UploadSongDialog.vue'

const route = useRoute()
const player = usePlayerStore()
const tab = ref('home')
const showUpload = ref(false)

watch(
  () => route.path,
  (path) => {
    if (path === '/') tab.value = 'home'
    else if (path.startsWith('/albums')) tab.value = 'albums'
    else if (path.startsWith('/artists')) tab.value = 'artists'
    else if (path.startsWith('/songs')) tab.value = 'songs'
  },
  { immediate: true },
)

function onUploaded() {
  showUpload.value = false
}
</script>
