<script lang="ts">
  import type { Snippet } from 'svelte';

  interface Props {
    open: boolean;
    title: string;
    submitLabel?: string;
    cancelLabel?: string;
    submitting?: boolean;
    bannerError?: string | null;
    size?: 'sm' | 'md' | 'lg';
    onClose: () => void;
    onSubmit: (event: SubmitEvent) => void;
    children?: Snippet;
  }

  let {
    open,
    title,
    submitLabel = 'Save',
    cancelLabel = 'Cancel',
    submitting = false,
    bannerError = null,
    size = 'lg',
    onClose,
    onSubmit,
    children
  }: Props = $props();

  const dialogSizeClass = $derived(size === 'sm' ? 'modal-sm' : size === 'lg' ? 'modal-lg' : '');

  function handleKeydown(event: KeyboardEvent): void {
    if (event.key === 'Escape' && !submitting) {
      onClose();
    }
  }
</script>

{#if open}
  <!-- State 4: Create / Edit Modal with FastAPI 422 & 409 validation feedback -->
  <div
    class="modal modal-blur fade show d-block"
    tabindex="-1"
    role="dialog"
    aria-modal="true"
    aria-label={title}
    data-ux-state="form"
    onkeydown={handleKeydown}
  >
    <div class={`modal-dialog ${dialogSizeClass} modal-fullscreen-sm-down`} role="document">
      <form class="modal-content" onsubmit={onSubmit} novalidate>
        <div class="modal-header">
          <h5 class="modal-title">{title}</h5>
          <button
            type="button"
            class="btn-close"
            aria-label="Close"
            disabled={submitting}
            onclick={onClose}
          ></button>
        </div>
        <div class="modal-body">
          {#if bannerError}
            <div class="alert alert-danger" role="alert" data-ux-state="error">{bannerError}</div>
          {/if}
          {@render children?.()}
        </div>
        <div class="modal-footer">
          <button type="button" class="btn me-auto" disabled={submitting} onclick={onClose}>
            {cancelLabel}
          </button>
          <button
            type="submit"
            class="btn btn-primary"
            class:btn-loading={submitting}
            disabled={submitting}
          >
            {submitLabel}
          </button>
        </div>
      </form>
    </div>
  </div>
  <div class="modal-backdrop fade show"></div>
{/if}
