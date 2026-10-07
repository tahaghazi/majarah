<script setup lang="ts">
defineProps<{ title?: string; text?: string; tone?: 'light' | 'dark' }>()
defineEmits<{ retry: [] }>()
</script>

<template>
  <StateBlock
    kind="error"
    :title="title || $t('states.errorTitle')"
    :text="text || $t('states.errorText')"
    :tone="tone"
    @retry="$emit('retry')"
  />
</template>
