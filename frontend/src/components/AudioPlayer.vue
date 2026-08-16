<template>
  <div v-if="player.hasTrack" class="player-bar fixed bottom-0 left-0 right-0 z-50">
    <div class="px-4 pt-3 pb-2 border-b border-white/5">
      <SeekBar
        :progress="player.progress"
        :duration="effectiveDuration"
        @seek="seek"
        @drag-start="isSeeking = true"
        @drag-end="isSeeking = false"
      />
    </div>

    <div class="px-4 py-3">
      <audio
        ref="audioEl"
        :src="player.currentTrack?.audio_url"
        @timeupdate="onTimeUpdate"
        @loadedmetadata="onLoaded"
        @seeked="onSeeked"
        @ended="onEnded"
      />

      <div class="max-w-6xl mx-auto flex items-center gap-3 sm:gap-4">
        <div class="flex items-center gap-3 min-w-0 flex-1">
          <CoverImage
            :src="player.currentTrack?.cover_url"
            :alt="player.currentTrack?.title"
            variant="song"
            size="sm"
            rounded="sm"
            class="flex-shrink-0"
          />
          <div class="min-w-0">
            <div class="text-sm font-medium text-white truncate">
              {{ demoTitle(player.currentTrack?.title) }}
            </div>
            <div class="text-xs text-neutral-400 truncate">
              {{ player.currentTrack?.artist_name || 'Неизвестный исполнитель' }}
            </div>
          </div>
        </div>

        <div class="flex items-center gap-1 sm:gap-2">
          <q-btn flat round dense icon="skip_previous" color="white" @click="player.prev()" />
          <q-btn
            round
            dense
            :icon="player.isPlaying ? 'pause' : 'play_arrow'"
            class="play-btn-yellow"
            @click="toggle"
          />
          <q-btn flat round dense icon="skip_next" color="white" @click="player.next()" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, computed } from 'vue'
import { usePlayerStore } from '@/stores/player'
import CoverImage from './CoverImage.vue'
import SeekBar from './SeekBar.vue'
import { demoTitle } from '@/utils/demo'

const player = usePlayerStore()
const audioEl = ref(null)
const isSeeking = ref(false)
const audioDuration = ref(0)

const effectiveDuration = computed(() =>
  audioDuration.value || player.duration || 0,
)

watch(
  () => player.currentTrack?.id,
  () => {
    audioDuration.value = 0
    isSeeking.value = false
    if (audioEl.value) audioEl.value.load()
  },
)

watch(() => player.pendingSeek, (time) => {
  if (time !== null && audioEl.value) {
    const max = effectiveDuration.value || audioEl.value.duration || time
    const clamped = Math.max(0, Math.min(time, max))
    isSeeking.value = true
    audioEl.value.currentTime = clamped
    player.setProgress(clamped)
    player.clearPendingSeek()
  }
})

watch(() => player.isPlaying, (playing) => {
  if (!audioEl.value) return
  if (playing) audioEl.value.play().catch(() => {})
  else audioEl.value.pause()
})

function toggle() {
  player.togglePlay()
}

function onTimeUpdate() {
  if (isSeeking.value || !audioEl.value) return
  player.setProgress(audioEl.value.currentTime)
}

function onLoaded() {
  if (!audioEl.value) return
  const dur = audioEl.value.duration
  if (Number.isFinite(dur) && dur > 0) {
    audioDuration.value = dur
    player.setDuration(dur)
  }
  if (player.isPlaying) audioEl.value.play().catch(() => {})
}

function onSeeked() {
  isSeeking.value = false
  if (audioEl.value) player.setProgress(audioEl.value.currentTime)
}

function onEnded() {
  player.next()
}

function seek(val) {
  if (!audioEl.value) return
  isSeeking.value = true
  const max = effectiveDuration.value || audioEl.value.duration || val
  const clamped = Math.max(0, Math.min(val, max))
  audioEl.value.currentTime = clamped
  player.setProgress(clamped)
}
</script>
