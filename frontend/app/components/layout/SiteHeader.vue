<script setup lang="ts">
/**
 * Fixed header that floats transparently over the dark hero of every page,
 * then turns into a slim frosted-navy bar once the visitor scrolls.
 */
const { t, locale, locales } = useI18n()
const switchLocalePath = useSwitchLocalePath()
const route = useRoute()
const localePath = useLocalePath()
const site = useSite()

const links = computed(() => [
  { to: '/', label: t('nav.home') },
  { to: '/about', label: t('nav.about') },
  { to: '/services', label: t('nav.services') },
  { to: '/projects', label: t('nav.projects') },
  { to: '/contact', label: t('nav.contact') },
])

const otherLocale = computed(() => locales.value.find((l) => l.code !== locale.value)!)
const isHome = computed(() => route.path === localePath('/'))
const animateLogo = computed(() => isHome.value && (site.value?.settings.intro_animation ?? true))

const isActive = (to: string) => {
  const target = localePath(to)
  return to === '/' ? route.path === target : route.path.startsWith(target)
}

const scrolled = ref(false)
const menuOpen = ref(false)
const solid = computed(() => scrolled.value || menuOpen.value)

const onScroll = () => {
  scrolled.value = window.scrollY > 24
}
onMounted(() => {
  onScroll()
  window.addEventListener('scroll', onScroll, { passive: true })
})
onBeforeUnmount(() => window.removeEventListener('scroll', onScroll))

watch(() => route.fullPath, () => (menuOpen.value = false))
</script>

<template>
  <header :class="['site-header fixed inset-x-0 top-0 z-40 text-white', { 'is-solid': solid }]">
    <!-- Skip link lives inside the banner landmark so all content sits in a landmark -->
    <a
      href="#main"
      class="sr-only-focusable fixed top-3 start-3 z-50 rounded-xs bg-gold-400 px-4 py-3 font-display text-sm text-navy-950"
    >
      {{ $t('nav.skip') }}
    </a>
    <div class="container-site flex h-(--header-h) items-center justify-between gap-3 md:gap-6">
      <BrandLogo tone="dark" :animate="animateLogo" class="header-logo shrink-0" />

      <nav :aria-label="$t('nav.primary')" class="hidden lg:block">
        <ul class="flex items-center gap-1">
          <li v-for="link in links" :key="link.to">
            <NuxtLinkLocale
              :to="link.to"
              :aria-current="isActive(link.to) ? 'page' : undefined"
              :class="[
                'nav-link relative block px-4 py-2 font-display text-[0.95rem] transition-colors',
                isActive(link.to) ? 'text-white' : 'text-blue-200 hover:text-white',
              ]"
            >
              {{ link.label }}
            </NuxtLinkLocale>
          </li>
        </ul>
      </nav>

      <div class="flex items-center gap-1 md:gap-2">
        <NuxtLink
          :to="switchLocalePath(otherLocale.code)"
          :lang="otherLocale.code"
          :hreflang="otherLocale.code"
          :aria-label="$t('nav.languageLabel')"
          class="inline-flex h-11 items-center gap-2 rounded-xs px-2 font-display text-sm text-blue-200 transition-colors hover:text-white sm:px-3"
        >
          <BrandIcon name="globe" :size="18" />
          <span class="hidden sm:inline">{{ $t('nav.language') }}</span>
          <span class="sm:hidden" aria-hidden="true">{{ $t('nav.languageShort') }}</span>
        </NuxtLink>
        <div class="hidden md:block">
          <BaseButton to="/contact?type=quote" variant="accent">{{ $t('nav.quote') }}</BaseButton>
        </div>
        <button
          type="button"
          class="inline-flex size-11 items-center justify-center rounded-xs text-white hover:bg-white/10 lg:hidden"
          :aria-expanded="menuOpen"
          aria-controls="mobile-menu"
          :aria-label="menuOpen ? $t('nav.closeMenu') : $t('nav.openMenu')"
          @click="menuOpen = !menuOpen"
        >
          <BrandIcon :name="menuOpen ? 'close' : 'menu'" />
        </button>
      </div>
    </div>

    <MobileMenu v-model:open="menuOpen" :links="links" :is-active="isActive" />
  </header>
</template>

<style scoped>
/* Transparent over the hero, with a soft top shade so links stay legible over any image */
.site-header {
  background: linear-gradient(to bottom, rgb(5 15 51 / 0.55), rgb(5 15 51 / 0));
  transition:
    background-color 0.35s var(--ease-out-quart),
    box-shadow 0.35s var(--ease-out-quart);
}
.site-header::before {
  content: '';
  position: absolute;
  inset: 0;
  z-index: -1;
  background: rgb(5 15 51 / 0.78);
  backdrop-filter: blur(14px) saturate(140%);
  -webkit-backdrop-filter: blur(14px) saturate(140%);
  opacity: 0;
  transition: opacity 0.35s var(--ease-out-quart);
}
.site-header.is-solid::before {
  opacity: 1;
}
.site-header.is-solid {
  box-shadow: 0 1px 0 rgb(196 214 234 / 0.12);
}

/* Logo eases down a step once the bar is solid */
.header-logo {
  --mark-h: 2.6rem;
  --wordmark-h: 1.7rem;
}
@media (min-width: 768px) {
  .header-logo {
    --mark-h: 3.25rem;
    --wordmark-h: 2.1rem;
  }
  .is-solid .header-logo {
    --mark-h: 2.75rem;
    --wordmark-h: 1.8rem;
  }
}
@media (max-width: 380px) {
  .header-logo :deep(.brand-wordmark) {
    --wordmark-h: 1.45rem;
  }
}

/* Active/hover indicator: a short gold line, like the logo's accent line */
.nav-link::after {
  content: '';
  position: absolute;
  inset-inline: 1rem;
  bottom: 0.2rem;
  height: 2px;
  background: var(--color-gold-400);
  transform: scaleX(0);
  transform-origin: var(--origin, left);
  transition: transform 0.35s var(--ease-out-quart);
}
[dir='rtl'] .nav-link::after {
  --origin: right;
}
.nav-link:hover::after,
.nav-link[aria-current='page']::after {
  transform: scaleX(1);
}

@media (prefers-reduced-transparency: reduce) {
  .site-header::before {
    background: var(--color-navy-950);
    backdrop-filter: none;
  }
}
</style>
