<template>
  <q-btn
    flat
    :icon="icon"
    :label="label"
    :color="color"
    :class="btnClass"
    @click="confirm"
  />
</template>

<script setup>
import { useQuasar } from 'quasar'

const props = defineProps({
  title: { type: String, required: true },
  message: { type: String, required: true },
  label: { type: String, default: 'Удалить' },
  icon: { type: String, default: 'delete' },
  color: { type: String, default: 'negative' },
  btnClass: { type: String, default: 'btn-secondary' },
})

const emit = defineEmits(['confirm'])

const $q = useQuasar()

function confirm() {
  $q.dialog({
    title: props.title,
    message: props.message,
    cancel: { label: 'Отмена', flat: true, color: 'white' },
    ok: { label: 'Удалить', color: 'negative', unelevated: true },
    persistent: true,
  }).onOk(() => emit('confirm'))
}
</script>
