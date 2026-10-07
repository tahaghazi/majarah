<script setup lang="ts">
/**
 * Phone-only bar fixed to the bottom of the screen with the two actions that
 * matter most: message on WhatsApp (or call) and request a quote. It appears
 * once the visitor scrolls past the first screen and stays out of the way on
 * the contact page, where the form is already present.
 */
const site = useSite()
const route = useRoute()
const localePath = useLocalePath()
const visible = ref(false)

const company = computed(() => site.value?.company)
const onContact = computed(() => route.path === localePath('/contact'))

onMounted(() => {
  const onScroll = () => (visible.value = window.scrollY > window.innerHeight * 0.6)
  onScroll()
  window.addEventListener('scroll', onScroll, { passive: true })
  onBeforeUnmount(() => window.removeEventListener('scroll', onScroll))
})
</script>

<template>
  <Transition name="bar">
    <nav
      v-if="!onContact"
      v-show="visible"
      :aria-label="$t('actions.label')"
      class="action-bar fixed inset-x-0 bottom-0 z-30 border-t border-white/10 bg-navy-950/90 px-4 pt-3 backdrop-blur-md md:hidden"
    >
      <div class="flex gap-3">
        <BaseButton
          v-if="company?.whatsapp"
          :href="whatsappHref(company.whatsapp)"
          external
          variant="outline-light"
          icon="whatsapp"
          :icon-end="false"
          class="flex-1"
        >
          {{ $t('actions.whatsapp') }}
        </BaseButton>
        <BaseButton
          v-else-if="company?.phone"
          :href="telHref(company.phone)"
          variant="outline-light"
          icon="phone"
          :icon-end="false"
          class="flex-1"
        >
          {{ $t('actions.call') }}
        </BaseButton>
        <BaseButton to="/contact?type=quote" variant="accent" icon="arrow" class="flex-1">
          {{ $t('nav.quote') }}
        </BaseButton>
      </div>
    </nav>
  </Transition>
</template>

<style scoped>
.action-bar {
  padding-bottom: calc(0.75rem + env(safe-area-inset-bottom, 0px));
}
.bar-enter-active,
.bar-leave-active {
  transition:
    transform 0.35s var(--ease-out-quart),
    opacity 0.35s ease;
}
.bar-enter-from,
.bar-leave-to {
  transform: translateY(100%);
  opacity: 0;
}
</style>
