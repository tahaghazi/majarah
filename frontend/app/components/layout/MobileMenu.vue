<script setup lang="ts">
/**
 * Full-height mobile navigation. Traps focus while open, closes on Escape,
 * returns focus to the toggle, and locks page scroll.
 */
defineProps<{
  links: { to: string; label: string }[]
  isActive: (to: string) => boolean
}>()
const open = defineModel<boolean>('open', { default: false })
const panel = ref<HTMLElement | null>(null)
const site = useSite()
let lastFocus: HTMLElement | null = null

const focusables = () =>
  Array.from(panel.value?.querySelectorAll<HTMLElement>('a[href], button:not([disabled])') || [])

function onKeydown(e: KeyboardEvent) {
  if (!open.value) return
  if (e.key === 'Escape') {
    open.value = false
    return
  }
  if (e.key === 'Tab') {
    const items = focusables()
    if (!items.length) return
    const first = items[0]!
    const last = items[items.length - 1]!
    if (e.shiftKey && document.activeElement === first) {
      e.preventDefault()
      last.focus()
    } else if (!e.shiftKey && document.activeElement === last) {
      e.preventDefault()
      first.focus()
    }
  }
}

watch(open, async (value) => {
  if (!import.meta.client) return
  document.documentElement.style.overflow = value ? 'hidden' : ''
  if (value) {
    lastFocus = document.activeElement as HTMLElement
    await nextTick()
    focusables()[0]?.focus()
  } else {
    lastFocus?.focus()
  }
})

onMounted(() => document.addEventListener('keydown', onKeydown))
onBeforeUnmount(() => {
  document.removeEventListener('keydown', onKeydown)
  document.documentElement.style.overflow = ''
})
</script>

<template>
  <!-- Teleported: the header's backdrop-filter would otherwise become the
       containing block for this fixed panel. -->
  <Teleport to="body">
  <Transition name="menu">
    <div
      v-show="open"
      id="mobile-menu"
      ref="panel"
      class="fixed inset-x-0 top-(--header-h) bottom-0 z-30 overflow-y-auto bg-navy-950 text-white lg:hidden"
      role="dialog"
      aria-modal="true"
      :aria-label="$t('nav.menu')"
    >
      <BrandLines class="absolute inset-0 size-full opacity-25" :tower="false" />
      <nav :aria-label="$t('nav.primary')" class="relative container-site flex min-h-full flex-col py-10">
        <ul class="flex flex-col">
          <li v-for="(link, i) in links" :key="link.to" class="menu-item border-b border-white/10" :style="{ '--i': i }">
            <NuxtLinkLocale
              :to="link.to"
              :aria-current="isActive(link.to) ? 'page' : undefined"
              class="flex items-center justify-between py-5 font-display text-2xl"
              :class="isActive(link.to) ? 'text-gold-400' : 'text-white'"
              @click="open = false"
            >
              {{ link.label }}
              <BrandIcon name="arrow" :size="20" class="flip-rtl opacity-50" />
            </NuxtLinkLocale>
          </li>
        </ul>
        <div class="mt-auto space-y-4 pt-10">
          <BaseButton to="/contact?type=quote" variant="accent" size="lg" class="w-full" @click="open = false">
            {{ $t('nav.quote') }}
          </BaseButton>
          <a
            v-if="site?.company.phone"
            :href="telHref(site.company.phone)"
            class="flex items-center gap-3 py-2 text-blue-200"
            dir="ltr"
          >
            <BrandIcon name="phone" :size="18" />
            {{ site.company.phone }}
          </a>
        </div>
      </nav>
    </div>
  </Transition>
  </Teleport>
</template>

<style scoped>
.menu-enter-active,
.menu-leave-active {
  transition:
    opacity 0.3s ease,
    clip-path 0.45s var(--ease-out-quart);
}
.menu-enter-from,
.menu-leave-to {
  opacity: 0;
  clip-path: inset(0 0 100% 0);
}
.menu-enter-to,
.menu-leave-from {
  clip-path: inset(0 0 0 0);
}
.menu-enter-active .menu-item {
  animation: item-in 0.5s var(--ease-out-quart) both;
  animation-delay: calc(0.08s + var(--i) * 0.05s);
}
@keyframes item-in {
  from {
    opacity: 0;
    transform: translateY(12px);
  }
}
</style>
