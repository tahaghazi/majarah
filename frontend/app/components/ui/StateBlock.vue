<script setup lang="ts">
/**
 * Shared loading / error / empty presentation. Use the thin wrappers
 * <LoadingState>, <ErrorState> and <EmptyState> in pages.
 */
const props = withDefaults(
  defineProps<{
    kind: 'loading' | 'error' | 'empty'
    title?: string
    text?: string
    tone?: 'light' | 'dark'
  }>(),
  { tone: 'light' },
)
const emit = defineEmits<{ retry: [] }>()
const icon = computed(() => ({ loading: 'clock', error: 'alert', empty: 'blueprint' })[props.kind])
</script>

<template>
  <div
    :role="kind === 'error' ? 'alert' : kind === 'loading' ? 'status' : undefined"
    :aria-live="kind === 'loading' ? 'polite' : undefined"
    :class="[
      'flex flex-col items-start gap-4 border-s-2 py-8 ps-6',
      kind === 'error' ? 'border-danger' : 'border-gold-500',
      tone === 'dark' ? 'text-blue-200' : 'text-muted',
    ]"
  >
    <span v-if="kind === 'loading'" class="flex items-center gap-3">
      <span class="size-5 animate-spin rounded-full border-2 border-current border-t-transparent" aria-hidden="true" />
      {{ title || $t('common.loading') }}
    </span>
    <template v-else>
      <BrandIcon :name="icon" :size="28" :class="kind === 'error' ? 'text-danger' : 'text-gold-500'" />
      <p v-if="title" :class="['font-display text-lg font-medium', tone === 'dark' ? 'text-white' : 'text-ink']">
        {{ title }}
      </p>
      <p v-if="text" class="max-w-prose">{{ text }}</p>
      <BaseButton v-if="kind === 'error'" variant="outline" @click="emit('retry')">
        {{ $t('common.retry') }}
      </BaseButton>
      <slot />
    </template>
  </div>
</template>
