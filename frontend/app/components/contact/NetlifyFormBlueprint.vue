<script setup lang="ts">
import { NETLIFY_FORM_NAME } from '~/composables/useContactForm'

/**
 * Hidden form that declares the enquiry fields to Netlify Forms. Netlify scans
 * the deployed HTML for it; the visible forms then post to it with JavaScript.
 * Rendered only in static data mode.
 */
</script>

<template>
  <form :name="NETLIFY_FORM_NAME" data-netlify="true" netlify-honeypot="website" enctype="multipart/form-data" hidden aria-hidden="true">
    <input type="text" name="kind" />
    <input type="text" name="name" />
    <input type="tel" name="phone" />
    <input type="email" name="email" />
    <input type="text" name="company" />
    <input type="text" name="service" />
    <textarea name="message" />
    <input type="file" name="attachment" />
    <input type="text" name="website" />
    <input type="text" name="source_page" />
  </form>
</template>
