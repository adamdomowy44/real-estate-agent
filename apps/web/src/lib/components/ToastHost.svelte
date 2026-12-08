<script lang="ts">
  import { toastStore } from '$lib/stores/toasts.svelte';
</script>

<!-- Rendered empty on page load so screen readers announce dynamic toasts -->
<div
  class="toast-container position-fixed bottom-0 end-0 p-3 pwa-safe-bottom"
  style="z-index: 1090; padding-bottom: calc(1rem + env(safe-area-inset-bottom, 0px));"
>
  {#each toastStore.items as toast (toast.id)}
    <div
      class="toast show"
      role={toast.tone === 'danger' ? 'alert' : 'status'}
      aria-live={toast.tone === 'danger' ? 'assertive' : 'polite'}
      aria-atomic="true"
    >
      <div class="toast-header">
        <span
          class="status-dot me-2"
          class:bg-success={toast.tone === 'success'}
          class:bg-danger={toast.tone === 'danger'}
          class:bg-info={toast.tone === 'info'}
          aria-hidden="true"
        ></span>
        <strong class="me-auto">{toast.title}</strong>
        <button
          type="button"
          class="ms-2 btn-close"
          aria-label="Close"
          onclick={() => toastStore.dismiss(toast.id)}
        ></button>
      </div>
      <div class="toast-body">{toast.message}</div>
    </div>
  {/each}
</div>
