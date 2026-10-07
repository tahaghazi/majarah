import tailwindcss from '@tailwindcss/vite'

const siteUrl = process.env.NUXT_PUBLIC_SITE_URL || 'http://localhost:3000'
const apiBase = process.env.NUXT_PUBLIC_API_BASE || 'http://localhost:8000/api/v1'
// Optional: serve Django's API and media through this Nuxt server (one public
// origin), e.g. API_PROXY_TARGET=http://127.0.0.1:8000 with NUXT_PUBLIC_API_BASE=/api/v1.
// Used by the GitHub Codespaces demo; leave unset in normal deployments.
const apiProxy = process.env.API_PROXY_TARGET?.replace(/\/$/, '')

export default defineNuxtConfig({
  compatibilityDate: '2026-10-01',
  devtools: { enabled: false },

  modules: [
    '@nuxtjs/i18n',
    '@nuxt/fonts',
    '@nuxtjs/robots',
    '@nuxtjs/sitemap',
    'nuxt-schema-org',
  ],

  css: ['~/assets/css/main.css'],

  // Components are referenced by file name (<ProjectCard>), folders are for organisation only.
  components: [{ path: '~/components', pathPrefix: false }],

  vite: {
    plugins: [tailwindcss()],
  },

  runtimeConfig: {
    // Server-only: lets SSR reach Django over an internal network address.
    // Falls back to the public base when unset. Never exposed to the browser.
    apiInternalBase: '',
    public: {
      apiBase,
      siteUrl,
    },
  },

  site: {
    url: siteUrl,
    name: 'خطوط المجرة للمقاولات',
    defaultLocale: 'ar',
  },

  app: {
    head: {
      htmlAttrs: { lang: 'ar', dir: 'rtl' },
      link: [
        { rel: 'icon', type: 'image/svg+xml', href: '/brand/logo-mark.svg' },
        { rel: 'icon', type: 'image/png', sizes: '32x32', href: '/favicon-32.png' },
        { rel: 'icon', type: 'image/png', sizes: '192x192', href: '/icon-192.png' },
        { rel: 'apple-touch-icon', href: '/apple-touch-icon.png' },
      ],
      meta: [
        { name: 'theme-color', content: '#0B1F5C' },
        { name: 'format-detection', content: 'telephone=no' },
      ],
    },
    pageTransition: { name: 'page', mode: 'out-in' },
  },

  i18n: {
    // Arabic is the primary language at "/", English lives under "/en".
    strategy: 'prefix_except_default',
    defaultLocale: 'ar',
    baseUrl: siteUrl,
    locales: [
      { code: 'ar', language: 'ar-SA', name: 'العربية', dir: 'rtl', file: 'ar.json' },
      { code: 'en', language: 'en', name: 'English', dir: 'ltr', file: 'en.json' },
    ],
    detectBrowserLanguage: false,
  },

  fonts: {
    families: [
      { name: 'Readex Pro', provider: 'google', weights: [300, 400, 500, 600], subsets: ['arabic', 'latin'] },
      { name: 'IBM Plex Sans Arabic', provider: 'google', weights: [400, 500], subsets: ['arabic', 'latin'] },
    ],
    defaults: { fallbacks: { 'sans-serif': ['Tahoma', 'Arial'] } },
  },


  sitemap: {
    sources: ['/api/__sitemap__/urls'],
  },

  robots: {
    // Disallow everything outside production builds to keep staging out of search.
    disallow: process.env.NUXT_PUBLIC_INDEXABLE === 'false' ? ['/'] : [],
  },

  nitro: {
    // Pre-compress static assets (gzip + brotli) at build time.
    compressPublicAssets: true,
  },

  routeRules: {
    // Server-render on demand, cache at the edge, revalidate in the background.
    '/**': { swr: process.env.NODE_ENV === 'production' ? 120 : false },
    ...(apiProxy
      ? {
          '/api/v1/**': { proxy: `${apiProxy}/api/v1/**`, cache: false },
          '/media/**': { proxy: `${apiProxy}/media/**`, cache: false },
        }
      : {}),
  },

  typescript: {
    strict: true,
  },

  experimental: {
    typedPages: false,
  },
})
