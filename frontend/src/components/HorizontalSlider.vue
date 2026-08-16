<template>
  <section class="mb-10 fade-in">
    <div class="flex items-end justify-between mb-4 px-1">
      <div>
        <h2 class="text-xl font-semibold text-white">{{ title }}</h2>
        <p v-if="subtitle" class="text-sm text-neutral-400 mt-0.5">{{ subtitle }}</p>
      </div>
      <router-link
        v-if="linkTo"
        :to="linkTo"
        class="link-accent text-sm"
      >
        Смотреть все →
      </router-link>
    </div>
    <div class="flex gap-4 overflow-x-auto slider-scroll pb-2 -mx-1 px-1">
      <slot />
    </div>
  </section>
</template>

<script setup>
defineProps({
  title: { type: String, required: true },
  subtitle: { type: String, default: '' },
  linkTo: { type: String, default: '' },
})
</script>
