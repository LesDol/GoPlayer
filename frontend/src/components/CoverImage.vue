<template>
  <img
    :src="resolvedSrc"
    :alt="alt"
    class="object-cover"
    :class="[roundedClass, sizeClass]"
    @error="onError"
  />
</template>

<script setup>
import { computed, ref } from 'vue'
import { DEFAULT_ALBUM_COVER, DEFAULT_SONG_COVER } from '@/utils/media'

const props = defineProps({
  src: { type: String, default: null },
  alt: { type: String, default: '' },
  size: { type: String, default: 'md' },
  rounded: { type: String, default: 'lg' },
  variant: { type: String, default: 'album' },
})

const failed = ref(false)

const fallback = computed(() =>
  props.variant === 'song' ? DEFAULT_SONG_COVER : DEFAULT_ALBUM_COVER,
)

const resolvedSrc = computed(() => {
  if (failed.value) return fallback.value
  return props.src || fallback.value
})

const sizeClass = computed(() => ({
  sm: 'w-12 h-12',
  md: 'w-full aspect-square',
  lg: 'w-full aspect-square',
}[props.size] || 'w-full aspect-square'))

const roundedClass = computed(() => ({
  sm: 'rounded-lg',
  md: 'rounded-xl',
  lg: 'rounded-2xl',
}[props.rounded] || 'rounded-xl'))

function onError() {
  failed.value = true
}
</script>
