/**
 * Single-origin demo mode: when NUXT_API_PROXY_TARGET is set (Codespaces, the
 * Render demo image), forward Django's paths to it unchanged, so visitors only
 * need this server's URL. Off by default; normal deployments host Django on
 * its own origin.
 */
const PREFIXES = ['/api/v1/', '/media/', '/admin', '/static/']

export default defineEventHandler((event) => {
  const target = (useRuntimeConfig(event).apiProxyTarget as string).replace(/\/$/, '')
  if (!target || !PREFIXES.some((p) => event.path.startsWith(p))) return
  return proxyRequest(event, target + event.path, {
    // Hand redirects (e.g. after the admin login) to the browser instead of following them here.
    fetchOptions: { redirect: 'manual' },
  })
})
