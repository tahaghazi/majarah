<script setup lang="ts">
/**
 * Three-field quote request for the end of the landing page (name, mobile,
 * service). Posts to the same contact API, with the same spam protection and
 * staff email, as a "quote" request. Success is shown only after the API
 * confirms; full details can be added on the contact page.
 */
const site = useSite()
const services = computed(() => site.value?.navigation.services || [])
const { values, errors, status, formError, loadToken, submit, reset } = useContactForm({ kind: 'quote' })

const formEl = ref<HTMLFormElement | null>(null)
const doneHeading = ref<HTMLElement | null>(null)

onMounted(loadToken)

async function onSubmit() {
  const ok = await submit()
  await nextTick()
  if (ok) doneHeading.value?.focus()
  else formEl.value?.querySelector<HTMLElement>('[aria-invalid="true"], [role="alert"]')?.focus()
}

function again() {
  reset()
  values.kind = 'quote'
}

const field =
  'block w-full rounded-xs border bg-white/[0.06] px-4 py-3.5 text-white placeholder:text-blue-200/70 transition-colors focus:border-gold-400 focus:outline-none focus:ring-2 focus:ring-gold-400/40'
</script>

<template>
  <div class="quick rounded-xs border border-white/15 bg-navy-950/60 p-6 backdrop-blur-md sm:p-8">
    <div v-if="status === 'success'" role="status" class="grid gap-4">
      <span class="flex size-12 items-center justify-center rounded-full bg-gold-400/15 text-gold-400">
        <BrandIcon name="check" :size="28" />
      </span>
      <h3 ref="doneHeading" tabindex="-1" class="font-display text-2xl font-semibold text-white focus:outline-none">
        {{ $t('contact.form.successTitle') }}
      </h3>
      <p class="text-blue-200">{{ $t('quick.successText') }}</p>
      <div class="flex flex-wrap gap-3">
        <BaseButton to="/contact?type=quote" variant="outline-light" size="md">{{ $t('quick.addDetails') }}</BaseButton>
        <BaseButton variant="text" class="text-blue-200!" @click="again">{{ $t('contact.form.another') }}</BaseButton>
      </div>
    </div>

    <form v-else ref="formEl" novalidate class="grid gap-5" @submit.prevent="onSubmit">
      <div>
        <h3 class="font-display text-xl font-semibold text-white">{{ $t('quick.title') }}</h3>
        <p class="mt-1 text-sm text-blue-200">{{ $t('quick.lead') }}</p>
      </div>

      <p
        v-if="status === 'error' && formError"
        role="alert"
        tabindex="-1"
        class="flex gap-2 border-s-2 border-red-300 bg-red-300/10 p-3 text-sm text-red-100 focus:outline-none"
      >
        <BrandIcon name="alert" :size="16" class="mt-0.5 shrink-0" />{{ formError }}
      </p>

      <div class="grid gap-5 sm:grid-cols-2">
        <div>
          <label for="q-name" class="mb-2 block font-display text-sm text-blue-100">{{ $t('contact.form.name') }}</label>
          <input
            id="q-name"
            v-model="values.name"
            type="text"
            autocomplete="name"
            maxlength="120"
            :aria-invalid="errors.name ? true : undefined"
            :aria-describedby="errors.name ? 'q-name-e' : undefined"
            :class="[field, errors.name ? 'border-red-300' : 'border-white/20']"
          />
          <p v-if="errors.name" id="q-name-e" class="mt-1.5 text-sm text-red-200">{{ errors.name }}</p>
        </div>
        <div>
          <label for="q-phone" class="mb-2 block font-display text-sm text-blue-100">{{ $t('contact.form.phone') }}</label>
          <input
            id="q-phone"
            v-model="values.phone"
            type="tel"
            inputmode="tel"
            autocomplete="tel"
            maxlength="30"
            dir="ltr"
            :aria-invalid="errors.phone ? true : undefined"
            :aria-describedby="errors.phone ? 'q-phone-e' : undefined"
            :class="[field, 'rtl:text-end', errors.phone ? 'border-red-300' : 'border-white/20']"
          />
          <p v-if="errors.phone" id="q-phone-e" class="mt-1.5 text-sm text-red-200">{{ errors.phone }}</p>
        </div>
      </div>

      <div v-if="services.length">
        <label for="q-service" class="mb-2 block font-display text-sm text-blue-100">
          {{ $t('contact.form.service') }}
          <span class="text-xs text-blue-200">({{ $t('contact.form.optional') }})</span>
        </label>
        <select id="q-service" v-model="values.service" :class="[field, 'border-white/20 [&>option]:text-ink']">
          <option value="">{{ $t('contact.form.serviceNone') }}</option>
          <option v-for="s in services" :key="s.slug" :value="s.slug">{{ s.title }}</option>
        </select>
      </div>

      <!-- Honeypot -->
      <div class="pointer-events-none absolute size-px overflow-hidden opacity-0 [clip:rect(0_0_0_0)]" aria-hidden="true">
        <label for="q-website">{{ $t('contact.form.honeypot') }}</label>
        <input id="q-website" v-model="values.website" type="text" tabindex="-1" autocomplete="off" />
      </div>

      <BaseButton type="submit" variant="accent" size="lg" icon="arrow" :loading="status === 'submitting'" class="w-full">
        {{ status === 'submitting' ? $t('contact.form.sending') : $t('quick.submit') }}
      </BaseButton>
      <p class="text-xs text-blue-200">{{ $t('quick.note') }}</p>
    </form>
  </div>
</template>
