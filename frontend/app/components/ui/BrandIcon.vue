<script setup lang="ts">
/**
 * Line-icon set used by CMS-managed content (services, values, advantages).
 * Names match backend/apps/core/choices.py → Icon. Unknown names fall back to "building".
 * Drawn on a 24px grid with a 1.5px stroke to echo the logo's line work.
 * `draw` makes the icon trace itself when its section scrolls into view.
 */
const props = withDefaults(defineProps<{ name: string; size?: number | string; draw?: boolean }>(), {
  size: 24,
  draw: false,
})

const ICONS: Record<string, string> = {
  building:
    'M4 21V5l8-2v18M12 7l8 2v12M2.5 21h19M7 8h2M7 11.5h2M7 15h2M15 11.5h2M15 15h2M15 18h2',
  tower: 'M9 21V6l3-3 3 3v15M6 21V11h3M15 13h3v8M12 7v2M12 11v2M12 15v2M3.5 21h17',
  crane: 'M5 21V4h1.5M5 4l14 0M6.5 4 5 7.5M19 4v5M17.5 9h3l-1.5 3zM3 21h6M8 4 5 7M5 11l3-3M5 15l3-3M5 18.5 8 16',
  blueprint: 'M4 4h12l4 4v12H4zM16 4v4h4M7 16l3-6 3 4 2-2 2 4M7 8h5',
  compass: 'M12 3v2M12 5l-6 16M12 5l6 16M8 14.5h8M12 5a2 2 0 1 0 0 0',
  ruler: 'M3 15 15 3l6 6L9 21zM7 11l2 2M10 8l2 2M13 5l2 2M5 13l1 1M8 10l1 1',
  layers: 'm12 3 9 5-9 5-9-5zM3 12l9 5 9-5M3 16l9 5 9-5',
  road: 'M9 3 5 21M15 3l4 18M12 4v2.5M12 10v3M12 16.5V20',
  bridge: 'M2 17h20M4 17v4M20 17v4M2 13c3 0 5-5 10-5s7 5 10 5M7 17v-6.5M12 17V8M17 17v-6.5',
  helmet: 'M4 16a8 8 0 0 1 16 0M3 16h18v2.5H3zM10 8V5.5h4V8M12 8v4',
  tools: 'M14.5 6.5a3.5 3.5 0 0 0 4.6 4.6L21 13l-8 8-1.9-1.9a3.5 3.5 0 0 0-4.6-4.6L3 11l8-8zM8 12l4 4',
  bolt: 'M13 2 4 14h7l-1 8 9-12h-7z',
  drop: 'M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11zM9 14.5a3 3 0 0 0 3 3',
  fan: 'M12 12m-1.5 0a1.5 1.5 0 1 0 3 0 1.5 1.5 0 1 0-3 0M12 10.5C12 6 13 3 15.5 3S19 6 14 10.5M13.5 12c4.5 0 7.5 1 7.5 3.5S18 19 13.5 14M12 13.5C12 18 11 21 8.5 21S5 18 10 13.5M10.5 12C6 12 3 11 3 8.5S6 5 10.5 10',
  brush: 'M19 3 9.5 12.5M14 3h7v7M4 21c3 0 6-1 6-4a2.5 2.5 0 0 0-5 0c0 1.5-.5 3-2 4z',
  home: 'M3 11 12 3l9 8M5 9.5V21h14V9.5M10 21v-6h4v6',
  factory: 'M3 21V10l6 4v-4l6 4V5h3v16zM2 21h20M7 17h2M12 17h2',
  shield: 'M12 3 4 6v6c0 4.5 3.4 8 8 9 4.6-1 8-4.5 8-9V6zM8.5 12l2.5 2.5 4.5-5',
  clock: 'M12 12m-9 0a9 9 0 1 0 18 0 9 9 0 1 0-18 0M12 7v5l3.5 2',
  users: 'M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zM2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 6.5M18 14a6.5 6.5 0 0 1 3.5 6',
  check: 'M12 12m-9 0a9 9 0 1 0 18 0 9 9 0 1 0-18 0M8 12.5l2.7 2.7L16 9.5',
  target: 'M12 12m-9 0a9 9 0 1 0 18 0 9 9 0 1 0-18 0M12 12m-5 0a5 5 0 1 0 10 0 5 5 0 1 0-10 0M12 12m-1 0a1 1 0 1 0 2 0 1 1 0 1 0-2 0',
  handshake: 'M2 11 6 7l4 1 3-2 3.5 1L22 11M2 11l4 4M22 11l-4 4M6 15l2.5 2.5M8.5 13l4 4M11 11l4 4M18 15l-3 3-1.5-1.5M13 6.5 9 10.5',
  chart: 'M3 3v18h18M7 16v-4M11 16V8M15 16v-6M19 16V5',
  leaf: 'M5 19c0-9 6-14 15-15-1 9-6 15-15 15zM5 19l7-7',
  star: 'm12 3 2.6 6.1 6.4.5-4.9 4.2 1.5 6.4L12 16.8l-5.6 3.4 1.5-6.4L3 9.6l6.4-.5z',
  // UI glyphs
  arrow: 'M4 12h16M14 6l6 6-6 6',
  phone: 'M5 3h4l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 5a2 2 0 0 1 2-2',
  mail: 'M3 5h18v14H3zM3 6l9 7 9-7',
  pin: 'M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21zM12 9.5m-2.5 0a2.5 2.5 0 1 0 5 0 2.5 2.5 0 1 0-5 0',
  whatsapp:
    'M4 20l1.3-4A8.5 8.5 0 1 1 8 18.7zM9 8.5c0 3.5 3 6.5 6.5 6.5l1-1.5-2-1-1 1a5 5 0 0 1-3-3l1-1-1-2z',
  menu: 'M3 7h18M3 12h18M3 17h12',
  close: 'M5 5l14 14M19 5 5 19',
  chevron: 'm9 6 6 6-6 6',
  globe: 'M12 12m-9 0a9 9 0 1 0 18 0 9 9 0 1 0-18 0M3 12h18M12 3c2.5 2.5 3.8 5.5 3.8 9s-1.3 6.5-3.8 9c-2.5-2.5-3.8-5.5-3.8-9S9.5 5.5 12 3',
  paperclip: 'M20 11.5 12 19.5a5 5 0 0 1-7-7l8.5-8.5a3.3 3.3 0 0 1 4.7 4.7l-8.5 8.5a1.7 1.7 0 0 1-2.4-2.4L15 7',
  alert: 'M12 3 2 20h20zM12 9.5v5M12 17v.5',
  plus: 'M12 5v14M5 12h14',
  expand: 'M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5',
  // Social platforms (simplified line marks)
  linkedin: 'M4 4h16v16H4zM8 10.5V16M8 7.5v.5M11.5 16v-5.5M11.5 13a2.5 2.5 0 0 1 5 0v3',
  x: 'M4 4h4.5L20 20h-4.5zM20 4l-6.6 7.2M4 20l6.6-7.2',
  instagram:
    'M7 3h10a4 4 0 0 1 4 4v10a4 4 0 0 1-4 4H7a4 4 0 0 1-4-4V7a4 4 0 0 1 4-4zM12 12m-3.5 0a3.5 3.5 0 1 0 7 0 3.5 3.5 0 1 0-7 0M17 6.5v.5',
  facebook: 'M14 21v-8h3l.5-3.5H14V7.5C14 6.5 14.5 6 15.5 6h2V3H15a4 4 0 0 0-4 4v2.5H8V13h3v8',
  youtube: 'M3 7.5C3 6 4 5 5.5 5h13C20 5 21 6 21 7.5v9c0 1.5-1 2.5-2.5 2.5h-13C4 19 3 18 3 16.5zM10 9v6l5-3z',
  snapchat:
    'M12 3c3 0 5 2 5 5v2.5l2 .5-1.5 1.5c.5 2 2 3 3.5 3.5-1 1-2.5 1-3 1.5L17 19c-2 0-3 1.5-5 1.5S9 19 7 19l-1-2c-.5-.5-2-.5-3-1.5C4.5 15 6 14 6.5 12L5 10.5l2-.5V8c0-3 2-5 5-5z',
  tiktok: 'M14 3v11.5a3.5 3.5 0 1 1-3.5-3.5M14 3c.5 2.5 2.5 4.5 5 4.5',
}

const d = computed(() => ICONS[props.name] ?? ICONS.building)
</script>

<template>
  <svg
    :width="size"
    :height="size"
    viewBox="0 0 24 24"
    fill="none"
    stroke="currentColor"
    stroke-width="1.5"
    stroke-linecap="round"
    stroke-linejoin="round"
    aria-hidden="true"
    focusable="false"
    :class="{ 'icon-draw': draw }"
  >
    <path :d="d" :pathLength="draw ? 1 : undefined" />
  </svg>
</template>
