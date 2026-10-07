<script setup lang="ts">
/**
 * Label + control + hint + error wiring for one form field.
 * The default slot receives the ids/attributes the control must bind so that
 * the label, hint and error are announced by screen readers.
 */
const props = defineProps<{
  label: string
  name: string
  error?: string
  hint?: string
  required?: boolean
}>()
const { t } = useI18n()
const id = `f-${props.name}`
const describedBy = computed(
  () => [props.hint && `${id}-hint`, props.error && `${id}-error`].filter(Boolean).join(' ') || undefined,
)
</script>

<template>
  <div>
    <label :for="id" class="mb-2 flex items-baseline gap-2 font-display text-sm font-medium text-ink">
      {{ label }}
      <span v-if="required" class="text-danger" aria-hidden="true">*</span>
      <span v-else class="text-xs font-normal text-muted">({{ t('contact.form.optional') }})</span>
    </label>
    <slot
      :id="id"
      :attrs="{
        id,
        name,
        'aria-invalid': error ? true : undefined,
        'aria-describedby': describedBy,
        'aria-required': required ? true : undefined,
      }"
    />
    <p v-if="hint" :id="`${id}-hint`" class="mt-2 text-xs text-muted">{{ hint }}</p>
    <p v-if="error" :id="`${id}-error`" class="mt-2 flex items-center gap-1.5 text-sm text-danger">
      <BrandIcon name="alert" :size="14" />{{ error }}
    </p>
  </div>
</template>
