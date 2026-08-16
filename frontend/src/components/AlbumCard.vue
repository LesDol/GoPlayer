<template>
  <router-link
    :to="`/albums/${album.id}`"
    class="block flex-shrink-0 w-40 sm:w-44 hover-lift fade-in"
  >
    <div class="glass-card overflow-hidden p-2">
      <CoverImage :src="album.cover_url" :alt="album.title" variant="album" rounded="lg" />
      <div class="mt-3 px-1">
        <div class="font-medium text-sm text-white truncate">{{ album.title }}</div>
        <router-link
          :to="`/artists/${album.artist_id}`"
          class="text-xs link-accent truncate block"
          @click.stop
        >
          {{ album.artist_name }}
        </router-link>
        <div v-if="album.genre_name" class="genre-badge inline-block mt-1.5 text-xs">
          {{ album.genre_name }}
        </div>
      </div>
    </div>
  </router-link>
</template>

<script setup>
import CoverImage from './CoverImage.vue'

defineProps({
  album: { type: Object, required: true },
})
</script>
