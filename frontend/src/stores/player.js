import { defineStore } from 'pinia'
import { computed, ref } from 'vue'

export const usePlayerStore = defineStore('player', () => {
  const currentTrack = ref(null)
  const isPlaying = ref(false)
  const progress = ref(0)
  const duration = ref(0)
  const queue = ref([])
  const queueIndex = ref(-1)
  const pendingSeek = ref(null)

  const hasTrack = computed(() => !!currentTrack.value)

  function playTrack(track) {
    currentTrack.value = track
    isPlaying.value = true
    progress.value = 0
    duration.value = track.duration || 0
  }

  function playQueue(tracks, startIndex = 0) {
    queue.value = tracks.filter((t) => t.audio_url)
    queueIndex.value = startIndex
    if (queue.value[startIndex]) {
      playTrack(queue.value[startIndex])
    }
  }

  function togglePlay() {
    isPlaying.value = !isPlaying.value
  }

  function pause() {
    isPlaying.value = false
  }

  function resume() {
    if (currentTrack.value) isPlaying.value = true
  }

  function setProgress(value) {
    progress.value = value
  }

  function setDuration(value) {
    duration.value = value
  }

  function seekTo(value) {
    progress.value = value
    pendingSeek.value = value
  }

  function clearPendingSeek() {
    pendingSeek.value = null
  }

  function next() {
    if (queue.value.length && queueIndex.value < queue.value.length - 1) {
      queueIndex.value++
      playTrack(queue.value[queueIndex.value])
    } else {
      isPlaying.value = false
    }
  }

  function prev() {
    if (queue.value.length && queueIndex.value > 0) {
      queueIndex.value--
      playTrack(queue.value[queueIndex.value])
    }
  }

  function stop() {
    isPlaying.value = false
    currentTrack.value = null
    progress.value = 0
    duration.value = 0
  }

  return {
    currentTrack,
    isPlaying,
    progress,
    duration,
    queue,
    pendingSeek,
    hasTrack,
    playTrack,
    playQueue,
    togglePlay,
    pause,
    resume,
    setProgress,
    setDuration,
    seekTo,
    clearPendingSeek,
    next,
    prev,
    stop,
  }
})
