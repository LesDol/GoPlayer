<template>
  <q-input
    :model-value="displayValue"
    :label="label"
    :outlined="outlined"
    :dense="dense"
    :dark="dark"
    :clearable="clearable"
    readonly
    class="year-picker"
    @clear="clear"
  >
    <template #append>
      <q-icon name="event" class="cursor-pointer">
        <q-popup-proxy cover transition-show="scale" transition-hide="scale">
          <q-date
            v-model="dateProxy"
            default-view="Years"
            years-in-month-view
            minimal
            dark
            @update:model-value="onPick"
          />
        </q-popup-proxy>
      </q-icon>
    </template>
  </q-input>
</template>

<script setup>
import { computed, ref, watch } from 'vue'

const props = defineProps({
  modelValue: { type: [Number, String, null], default: null },
  label: { type: String, default: 'Год' },
  outlined: { type: Boolean, default: true },
  dense: { type: Boolean, default: false },
  dark: { type: Boolean, default: true },
  clearable: { type: Boolean, default: false },
})

const emit = defineEmits(['update:modelValue'])

const dateProxy = ref('')

const displayValue = computed(() => {
  if (props.modelValue === null || props.modelValue === '' || props.modelValue === undefined) {
    return ''
  }
  return String(props.modelValue)
})

watch(
  () => props.modelValue,
  (val) => {
    if (val) dateProxy.value = `${val}/01/01`
    else dateProxy.value = ''
  },
  { immediate: true },
)

function onPick(val) {
  if (!val) return
  const year = parseInt(val.split('/')[0], 10)
  if (!Number.isNaN(year)) {
    emit('update:modelValue', year)
  }
}

function clear() {
  emit('update:modelValue', null)
}
</script>
