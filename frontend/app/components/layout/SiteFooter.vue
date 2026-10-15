<script setup lang="ts">
/**
 * Dark footer: the reversed logo sits directly on the night background (no
 * white panel), with a large, faint wordmark set into the background.
 */
const site = useSite()
const { t, locale } = useI18n()
const listSep = computed(() => (locale.value === 'ar' ? '، ' : ', '))
const company = computed(() => site.value?.company)
const services = computed(() => site.value?.navigation.services.slice(0, 6) || [])
const year = new Date().getFullYear()

const explore = computed(() => [
  { to: '/about', label: t('nav.about') },
  { to: '/services', label: t('nav.services') },
  { to: '/projects', label: t('nav.projects') },
  { to: '/contact', label: t('nav.contact') },
  { to: '/contact?type=quote', label: t('nav.quote') },
])
</script>

<template>
  <footer class="grain relative isolate overflow-hidden bg-navy-950 text-blue-200">
    <div
      class="h-px bg-[linear-gradient(90deg,transparent,var(--color-blue-700)_20%,var(--color-blue-500)_60%,var(--color-gold-500)_85%,transparent)]"
      aria-hidden="true"
    />

    <!-- Large, faint wordmark set into the background -->
    <p
      class="watermark pointer-events-none absolute inset-x-0 bottom-10 -z-10 text-center font-display leading-none font-semibold whitespace-nowrap select-none md:bottom-6"
      aria-hidden="true"
    >
      {{ locale === 'ar' ? 'خطوط المجرة' : 'AL-MAJARAH' }}
    </p>

    <div class="container-site grid gap-12 pt-16 pb-12 md:grid-cols-2 lg:grid-cols-12 lg:gap-8 lg:pt-20">
      <div class="lg:col-span-4">
        <BrandLogo tone="dark" class="footer-logo" />
        <p class="mt-6 max-w-xs text-sm leading-relaxed">{{ company?.tagline || $t('footer.about') }}</p>
        <ul v-if="company?.social_links.length" class="mt-6 flex gap-2" :aria-label="$t('contact.follow')">
          <li v-for="s in company.social_links" :key="s.url">
            <a
              :href="s.url"
              target="_blank"
              rel="noopener noreferrer"
              :aria-label="s.platform"
              class="inline-flex size-10 items-center justify-center rounded-xs border border-white/15 transition-colors hover:border-gold-400 hover:text-gold-400"
            >
              <BrandIcon :name="s.platform" :size="18" />
            </a>
          </li>
        </ul>
      </div>

      <nav :aria-label="$t('footer.explore')" class="lg:col-span-2 lg:col-start-6">
        <h2 class="mb-5 font-display text-sm font-medium text-white">{{ $t('footer.explore') }}</h2>
        <ul class="space-y-3 text-sm">
          <li v-for="l in explore" :key="l.to">
            <NuxtLinkLocale :to="l.to" class="transition-colors hover:text-white">{{ l.label }}</NuxtLinkLocale>
          </li>
        </ul>
      </nav>

      <nav v-if="services.length" :aria-label="$t('footer.services')" class="lg:col-span-3">
        <h2 class="mb-5 font-display text-sm font-medium text-white">{{ $t('footer.services') }}</h2>
        <ul class="space-y-3 text-sm">
          <li v-for="s in services" :key="s.slug">
            <NuxtLinkLocale :to="`/services/${s.slug}`" class="transition-colors hover:text-white">{{ s.title }}</NuxtLinkLocale>
          </li>
        </ul>
      </nav>

      <div class="lg:col-span-2">
        <h2 class="mb-5 font-display text-sm font-medium text-white">{{ $t('footer.contact') }}</h2>
        <ul class="space-y-3 text-sm">
          <li v-if="company?.phone">
            <a :href="telHref(company.phone)" class="inline-flex items-center gap-3 hover:text-white" dir="ltr">
              <BrandIcon name="phone" :size="16" class="text-gold-400" />{{ company.phone }}
            </a>
          </li>
          <li v-if="company?.email">
            <a :href="`mailto:${company.email}`" class="inline-flex items-center gap-3 break-all hover:text-white">
              <BrandIcon name="mail" :size="16" class="shrink-0 text-gold-400" />{{ company.email }}
            </a>
          </li>
          <li v-if="company?.email_secondary">
            <a :href="`mailto:${company.email_secondary}`" class="inline-flex items-center gap-3 break-all hover:text-white">
              <BrandIcon name="mail" :size="16" class="shrink-0 text-gold-400" />{{ company.email_secondary }}
            </a>
          </li>
          <li v-if="company?.address || company?.city" class="flex gap-3">
            <BrandIcon name="pin" :size="16" class="mt-1 shrink-0 text-gold-400" />
            <span>{{ [company.address, company.city].filter(Boolean).join(listSep) }}</span>
          </li>
          <li v-if="!company?.phone && !company?.email">
            <NuxtLinkLocale to="/contact" class="hover:text-white">{{ $t('nav.contact') }}</NuxtLinkLocale>
          </li>
        </ul>
      </div>
    </div>

    <div class="border-t border-white/10">
      <div class="container-site flex flex-col gap-2 py-6 pb-28 text-xs text-blue-200/80 md:flex-row md:justify-between md:pb-6">
        <p>© {{ year }} {{ company?.name || $t('brand.name') }}. {{ $t('footer.rights') }}</p>
        <p v-if="company?.commercial_registration">
          {{ $t('footer.cr', { number: company.commercial_registration }) }}
        </p>
      </div>
    </div>
  </footer>
</template>

<style scoped>
.footer-logo {
  --mark-h: 4.5rem;
  --wordmark-h: 2.6rem;
}
.watermark {
  font-size: clamp(5rem, 2rem + 14vw, 15rem);
  color: transparent;
  -webkit-text-stroke: 1px rgb(196 214 234 / 0.07);
  background: linear-gradient(to top, rgb(196 214 234 / 0.06), transparent 75%);
  -webkit-background-clip: text;
  background-clip: text;
}
</style>
