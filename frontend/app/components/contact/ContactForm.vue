<script setup lang="ts">
const route = useRoute()
const site = useSite()

const { values, file, errors, status, formError, loadToken, submit, reset } = useContactForm({
  kind: route.query.type === 'quote' ? 'quote' : 'general',
  service: typeof route.query.service === 'string' ? route.query.service : '',
})

const services = computed(() => site.value?.navigation.services || [])
const formEl = ref<HTMLFormElement | null>(null)
const successHeading = ref<HTMLElement | null>(null)
const errorBox = ref<HTMLElement | null>(null)
const fileInput = ref<HTMLInputElement | null>(null)

onMounted(loadToken)

async function onSubmit() {
  const ok = await submit()
  await nextTick()
  if (ok) {
    successHeading.value?.focus()
    return
  }
  // Move focus to the first invalid field, or to the error summary.
  const firstInvalid = formEl.value?.querySelector<HTMLElement>('[aria-invalid="true"]')
  ;(firstInvalid || errorBox.value)?.focus()
}

function onFile(e: Event) {
  file.value = (e.target as HTMLInputElement).files?.[0] || null
  delete errors.value.attachment
}
function clearFile() {
  file.value = null
  if (fileInput.value) fileInput.value.value = ''
}

const fieldClass = (name: string) => [
  'block w-full rounded-xs border bg-surface px-4 py-3 text-ink placeholder:text-muted/70 transition-colors',
  'focus:border-navy-900 focus:outline-none focus:ring-2 focus:ring-gold-400/50',
  errors.value[name] ? 'border-danger' : 'border-line hover:border-blue-500',
]
const fileSize = computed(() => (file.value ? `${(file.value.size / 1024 / 1024).toFixed(1)} MB` : ''))
</script>

<template>
  <div>
    <!-- Success: shown only after the API confirmed the request was stored -->
    <div v-if="status === 'success'" class="py-6" role="status">
      <span class="flex size-14 items-center justify-center rounded-full bg-success/10 text-success">
        <BrandIcon name="check" :size="32" />
      </span>
      <h2 ref="successHeading" tabindex="-1" class="mt-8 font-display text-3xl font-semibold text-navy-900 focus:outline-none">
        {{ $t('contact.form.successTitle') }}
      </h2>
      <p class="mt-4 max-w-lg text-lg text-ink-soft">{{ $t('contact.form.successText') }}</p>
      <BaseButton variant="outline" class="mt-10" @click="reset">{{ $t('contact.form.another') }}</BaseButton>
    </div>

    <form v-else ref="formEl" novalidate class="space-y-7" @submit.prevent="onSubmit">
      <h2 class="font-display text-2xl font-semibold text-navy-900">{{ $t('contact.form.title') }}</h2>

      <div
        v-if="status === 'error' && formError"
        ref="errorBox"
        tabindex="-1"
        role="alert"
        class="flex gap-3 border-s-2 border-danger bg-danger/5 p-4 text-sm text-danger focus:outline-none"
      >
        <BrandIcon name="alert" :size="18" class="mt-0.5 shrink-0" />
        <div>
          <p class="font-medium">{{ $t('contact.form.errorTitle') }}</p>
          <p class="mt-1">{{ formError }}</p>
        </div>
      </div>

      <fieldset>
        <legend class="mb-3 font-display text-sm font-medium text-ink">{{ $t('contact.form.kind') }}</legend>
        <div class="inline-flex rounded-xs border border-line bg-paper p-1">
          <label
            v-for="k in (['general', 'quote'] as const)"
            :key="k"
            :class="[
              'cursor-pointer rounded-xs px-4 py-2 text-sm transition-colors has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-gold-500',
              values.kind === k ? 'bg-navy-900 text-white' : 'text-ink-soft hover:text-navy-900',
            ]"
          >
            <input v-model="values.kind" type="radio" name="kind" :value="k" class="sr-only" />
            {{ k === 'quote' ? $t('contact.form.kindQuote') : $t('contact.form.kindGeneral') }}
          </label>
        </div>
      </fieldset>

      <div class="grid gap-7 md:grid-cols-2">
        <FormField v-slot="{ attrs }" :label="$t('contact.form.name')" name="name" :error="errors.name" required>
          <input v-bind="attrs" v-model="values.name" type="text" autocomplete="name" maxlength="120" :class="fieldClass('name')" />
        </FormField>
        <FormField v-slot="{ attrs }" :label="$t('contact.form.phone')" name="phone" :error="errors.phone" required>
          <input v-bind="attrs" v-model="values.phone" type="tel" autocomplete="tel" inputmode="tel" maxlength="30" dir="ltr" :class="[fieldClass('phone'), 'rtl:text-end']" />
        </FormField>
        <FormField v-slot="{ attrs }" :label="$t('contact.form.email')" name="email" :error="errors.email">
          <input v-bind="attrs" v-model="values.email" type="email" autocomplete="email" maxlength="254" dir="ltr" :class="[fieldClass('email'), 'rtl:text-end']" />
        </FormField>
        <FormField v-slot="{ attrs }" :label="$t('contact.form.company')" name="company" :error="errors.company">
          <input v-bind="attrs" v-model="values.company" type="text" autocomplete="organization" maxlength="150" :class="fieldClass('company')" />
        </FormField>
      </div>

      <FormField v-if="services.length" v-slot="{ attrs }" :label="$t('contact.form.service')" name="service" :error="errors.service">
        <select v-bind="attrs" v-model="values.service" :class="fieldClass('service')">
          <option value="">{{ $t('contact.form.serviceNone') }}</option>
          <option v-for="s in services" :key="s.slug" :value="s.slug">{{ s.title }}</option>
        </select>
      </FormField>

      <FormField
        v-slot="{ attrs }"
        :label="$t('contact.form.message')"
        name="message"
        :error="errors.message"
        :hint="$t('contact.form.messageHint')"
        :required="values.kind !== 'quote'"
      >
        <textarea v-bind="attrs" v-model="values.message" rows="6" maxlength="5000" :class="fieldClass('message')" />
      </FormField>

      <FormField
        v-slot="{ attrs }"
        :label="$t('contact.form.attachment')"
        name="attachment"
        :error="errors.attachment"
        :hint="$t('contact.form.attachmentHint')"
      >
        <div class="flex flex-wrap items-center gap-3">
          <label
            :class="[
              'inline-flex cursor-pointer items-center gap-2 rounded-xs border border-dashed px-4 py-3 text-sm text-ink-soft transition-colors hover:border-navy-900 hover:text-navy-900 has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-gold-500',
              errors.attachment ? 'border-danger' : 'border-line',
            ]"
          >
            <BrandIcon name="paperclip" :size="18" />
            <span>{{ file ? file.name : $t('contact.form.attachment') }}</span>
            <input
              ref="fileInput"
              v-bind="attrs"
              type="file"
              class="sr-only"
              accept=".pdf,.docx,.xlsx,.jpg,.jpeg,.png,.webp"
              @change="onFile"
            />
          </label>
          <span v-if="file" class="text-xs text-muted" dir="ltr">{{ fileSize }}</span>
          <button v-if="file" type="button" class="text-sm text-danger underline-offset-4 hover:underline" @click="clearFile">
            {{ $t('contact.form.attachmentRemove') }}
          </button>
        </div>
      </FormField>

      <!-- Honeypot: invisible to people and assistive tech; bots tend to fill it. -->
      <div class="pointer-events-none absolute size-px overflow-hidden opacity-0 [clip:rect(0_0_0_0)]" aria-hidden="true">
        <label for="f-website">{{ $t('contact.form.honeypot') }}</label>
        <input id="f-website" v-model="values.website" type="text" name="website" tabindex="-1" autocomplete="off" />
      </div>

      <div class="flex flex-wrap items-center gap-6 border-t border-line pt-7">
        <BaseButton type="submit" size="lg" icon="arrow" :loading="status === 'submitting'">
          {{ status === 'submitting' ? $t('contact.form.sending') : $t('contact.form.submit') }}
        </BaseButton>
        <p class="text-xs text-muted"><span class="text-danger">*</span> {{ $t('contact.form.required') }}</p>
      </div>
    </form>
  </div>
</template>
