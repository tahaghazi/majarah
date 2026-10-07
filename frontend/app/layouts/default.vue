<template>
  <div class="flex min-h-svh flex-col">
    <SiteHeader />
    <main id="main" tabindex="-1" class="flex-1 focus:outline-none">
      <slot />
    </main>
    <SiteFooter />
    <MobileActionBar />
  </div>
</template>
