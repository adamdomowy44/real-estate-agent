<script lang="ts">
  import type { Snippet } from 'svelte';

  interface Props {
    open: boolean;
    title: string;
    confirmLabel?: string;
    cancelLabel?: string;
    tone?: 'danger' | 'warning';
    pending?: boolean;
    onCancel: () => void;
    onConfirm: () => void;
    children?: Snippet;
  }

  let {
    open,
    title,
    confirmLabel = 'Delete',
    cancelLabel = 'Cancel',
    tone = 'danger',
    pending = false,
    onCancel,
    onConfirm,
    children
  }: Props = $props();

  function handleKeydown(event: KeyboardEvent): void {
    if (event.key === 'Escape' && !pending) {
      onCancel();
    }
  }
</script>

{#if open}
  <!-- State 5: Destructive Confirmation Modal -->
  <div
    class="modal modal-blur fade show d-block"
    tabindex="-1"
    role="dialog"
    aria-modal="true"
    aria-label={title}
    data-ux-state="destructive"
    onkeydown={handleKeydown}
  >
    <div class="modal-dialog modal-sm" role="document">
      <div class="modal-content">
        <button
          type="button"
          class="btn-close"
          aria-label="Close"
          disabled={pending}
          onclick={onCancel}
        ></button>
        <div class={`modal-status bg-${tone}`}></div>
        <div class="modal-body text-center py-4">
          <svg
            xmlns="http://www.w3.org/2000/svg"
            class={`icon mb-2 text-${tone} icon-lg`}
            width="24"
            height="24"
            viewBox="0 0 24 24"
            stroke-width="2"
            stroke="currentColor"
            fill="none"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
            focusable="false"
          >
            <path d="M12 9v4" />
            <path d="M10.363 3.591l-8.106 13.534a1.914 1.914 0 0 0 1.636 2.871h16.214a1.914 1.914 0 0 0 1.636 -2.87l-8.106 -13.536a1.914 1.914 0 0 0 -3.274 0z" />
            <path d="M12 16h.01" />
          </svg>
          <h3>{title}</h3>
          <div class="text-secondary">
            {@render children?.()}
          </div>
        </div>
        <div class="modal-footer">
          <div class="w-100">
            <div class="row">
              <div class="col">
                <button type="button" class="btn w-100" disabled={pending} onclick={onCancel}>
                  {cancelLabel}
                </button>
              </div>
              <div class="col">
                <button
                  type="button"
                  class={`btn btn-${tone} w-100`}
                  class:btn-loading={pending}
                  disabled={pending}
                  onclick={onConfirm}
                >
                  {confirmLabel}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
  <div class="modal-backdrop fade show"></div>
{/if}
