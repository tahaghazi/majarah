import tailwindcss from '@tailwindcss/vite'

// Netlify sets URL at build time to the site's primary address.
const siteUrl = process.env.NUXT_PUBLIC_SITE_URL || process.env.URL || 'http://localhost:3000'
const dataSource = process.env.NUXT_PUBLIC_DATA_SOURCE || 'static'
const apiBase = process.env.NUXT_PUBLIC_API_BASE || (dataSource === 'api' ? 'http://localhost:8000/api/v1' : '')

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
    // Server-only: when set (e.g. http://127.0.0.1:8000), this server forwards /api/v1, /media,
    // /admin and /static to Django so the whole demo runs on one origin. See server/middleware.
    apiProxyTarget: '',
    public: {
      // 'static' (default): content comes from the snapshot in public/data, no backend needed.
      // 'api': live Django API at apiBase.
      dataSource,
      // Static mode: form service URL for enquiries (e.g. https://formsubmit.co/ajax/<email>).
      // Empty = Netlify Forms.
      formEndpoint: process.env.NUXT_PUBLIC_FORM_ENDPOINT || '',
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
    // Static data mode: `nuxt generate` renders every page reachable from these.
    prerender: dataSource === 'static' ? { routes: ['/', '/en'], crawlLinks: true } : undefined,
  },

  routeRules: {
    // Server-render on demand, cache at the edge, revalidate in the background.
    '/**': { swr: process.env.NODE_ENV === 'production' && dataSource !== 'static' ? 120 : false },
  },

  typescript: {
    strict: true,
  },

  experimental: {
    typedPages: false,
  },
})
