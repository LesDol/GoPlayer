<template>
  <div class="seek-bar">
    <div class="flex items-center gap-2 mb-1">
      <span class="text-xs text-neutral-500 w-10 text-right tabular-nums">{{ formatDuration(displayProgress) }}</span>
      <q-slider
        :model-value="displayProgress"
        :max="maxDuration"
        :disable="true"
        color="amber"
        track-color="grey-8"
        class="flex-1 seek-slider"
      />
      <span class="text-xs text-neutral-500 w-10 tabular-nums">{{ formatDuration(maxDuration) }}</span>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { formatDuration } from '@/utils/media'

const props = defineProps({
  progress: { type: Number, default: 0 },
  duration: { type: Number, default: 0 },
})

const emit = defineEmits(['seek', 'drag-start', 'drag-end'])

const dragging = ref(false)
const dragValue = ref(0)

const maxDuration = computed(() => props.duration || 1)

const displayProgress = computed(() =>
  dragging.value ? dragValue.value : props.progress,
)

watch(() => props.progress, (val) => {
  if (!dragging.value) dragValue.value = val
})

function onDrag(val) {
  if (!dragging.value) {
    dragging.value = true
    emit('drag-start')
  }
  dragValue.value = val
}

function onSeekCommit(val) {
  dragging.value = false
  emit('drag-end')
  emit('seek', val)
}
</script>

<style scoped>
.seek-slider :deep(.q-slider__track-container) {
  height: 6px;
}

.seek-slider :deep(.q-slider__thumb) {
  width: 14px;
  height: 14px;
}
</style>
