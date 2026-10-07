<script setup lang="ts">
/**
 * One button for the whole site. Renders a localised link when `to` is set,
 * an external anchor for `href`, otherwise a <button>.
 *
 * variant: primary (navy) · accent (gold, for dark backgrounds) · outline · outline-light · text
 */
type Variant = 'primary' | 'accent' | 'outline' | 'outline-light' | 'text'

const props = withDefaults(
  defineProps<{
    to?: string | Record<string, unknown>
    href?: string
    variant?: Variant
    size?: 'md' | 'lg'
    icon?: string
    iconEnd?: boolean
    type?: 'button' | 'submit'
    disabled?: boolean
    loading?: boolean
    external?: boolean
  }>(),
  { variant: 'primary', size: 'md', iconEnd: true, type: 'button' },
)

const classes = computed(() => [
  'group/btn relative inline-flex items-center justify-center gap-2.5 font-display font-medium whitespace-nowrap',
  'rounded-xs transition-[background-color,color,border-color,box-shadow] duration-300 ease-out-quart',
  'disabled:cursor-not-allowed disabled:opacity-60',
  props.size === 'lg' ? 'h-14 px-7 text-base' : 'h-12 px-5 text-sm',
  {
    primary: 'bg-navy-900 text-white hover:bg-blue-700 shadow-lift',
    accent: 'bg-gold-400 text-navy-950 hover:bg-gold-200',
    outline: 'border border-navy-900/25 text-navy-900 hover:border-navy-900 hover:bg-navy-900 hover:text-white',
    'outline-light': 'border border-white/35 text-white hover:border-white hover:bg-white hover:text-navy-900',
    text: 'h-auto px-0 text-blue-700 hover:text-navy-900 underline-offset-8 decoration-gold-500 decoration-2 hover:underline',
  }[props.variant],
])

const isArrow = computed(() => props.icon === 'arrow' || props.icon === 'chevron')
// Directional icons point "forward" in the reading direction.
const iconClass = computed(() => [
  props.iconEnd ? 'order-last' : 'order-first',
  isArrow.value &&
    'flip-rtl transition-transform duration-300 group-hover/btn:translate-x-0.5 rtl:group-hover/btn:-translate-x-0.5',
])
</script>

<template>
  <NuxtLinkLocale v-if="to" :to="to" :class="classes">
    <slot />
    <BrandIcon v-if="icon" :name="icon" :size="18" :class="iconClass" />
  </NuxtLinkLocale>
  <a
    v-else-if="href"
    :href="href"
    :class="classes"
    :target="external ? '_blank' : undefined"
    :rel="external ? 'noopener noreferrer' : undefined"
  >
    <slot />
    <BrandIcon v-if="icon" :name="icon" :size="18" :class="iconClass" />
  </a>
  <button v-else :type="type" :class="classes" :disabled="disabled || loading" :aria-busy="loading || undefined">
    <span
      v-if="loading"
      class="size-4 animate-spin rounded-full border-2 border-current border-t-transparent"
      aria-hidden="true"
    />
    <slot />
    <BrandIcon v-if="icon && !loading" :name="icon" :size="18" :class="iconClass" />
  </button>
</template>
