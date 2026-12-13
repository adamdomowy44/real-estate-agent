<script lang="ts">
  import type { Snippet } from 'svelte';
  import type { ParsedApiError } from '$lib/api/errors';

  interface Props {
    loading?: boolean;
    isEmpty?: boolean;
    populated?: boolean;
    error?: ParsedApiError | null;
    degradedMessage?: string | null;
    offline?: boolean;
    offlineMessage?: string;
    skeletonRows?: number;
    emptyTitle?: string;
    emptySubtitle?: string;
    emptyActionLabel?: string;
    retryLabel?: string;
    onRetry?: () => void;
    onEmptyAction?: () => void;
    header?: Snippet;
    loadingContent?: Snippet;
    emptyContent?: Snippet;
    children?: Snippet;
    footer?: Snippet;
  }

  let {
    loading = false,
    isEmpty = false,
    populated = false,
    error = null,
    degradedMessage = null,
    offline = false,
    offlineMessage = 'Connection offline. Live updates will resume automatically when back online.',
    skeletonRows = 4,
    emptyTitle = 'No data found',
    emptySubtitle = 'Create your first entry or adjust the active filters.',
    emptyActionLabel,
    retryLabel = 'Retry',
    onRetry,
    onEmptyAction,
    header,
    loadingContent,
    emptyContent,
    children,
    footer
  }: Props = $props();

  const rowIndexes = $derived(Array.from({ length: Math.max(1, skeletonRows) }, (_, idx) => idx + 1));
</script>

{#if offline}
  <!-- State 7: Offline / Reconnecting banner -->
  <div class="alert alert-warning" role="status" aria-live="polite" data-ux-state="offline">
    <div class="d-flex align-items-center justify-content-between gap-3">
      <div>
        <strong>Offline:</strong>
        {offlineMessage}
      </div>
      {#if onRetry}
        <button type="button" class="btn btn-sm btn-warning" onclick={onRetry}>
          {retryLabel}
        </button>
      {/if}
    </div>
  </div>
{/if}

{#if degradedMessage}
  <!-- State 6: Degraded / Partial data banner -->
  <div class="alert alert-warning" role="status" aria-live="polite" data-ux-state="degraded">
    <div class="d-flex align-items-center justify-content-between gap-3">
      <div>
        <strong>Partial data:</strong>
        {degradedMessage}
      </div>
      {#if onRetry}
        <button type="button" class="btn btn-sm btn-warning" onclick={onRetry}>
          {retryLabel}
        </button>
      {/if}
    </div>
  </div>
{/if}

{#if error}
  <!-- State 4: Error (422 / 409 / 403 / 401 / 500 / Network) -->
  <div class="alert alert-danger alert-dismissible" role="alert" data-ux-state="error">
    <div class="d-flex align-items-center justify-content-between gap-3">
      <div>
        <strong>HTTP {error.status || 'Network'}:</strong>
        {error.formError}
      </div>
      {#if onRetry}
        <button type="button" class="btn btn-sm btn-danger" onclick={onRetry}>
          {retryLabel}
        </button>
      {/if}
    </div>
  </div>
{/if}

<div class="card">
  {#if header}
    <div class="card-header">
      {@render header()}
    </div>
  {/if}

  {#if loading}
    <!-- State 1: Loading skeleton -->
    {#if loadingContent}
      {@render loadingContent()}
    {:else}
      <div class="card-body placeholder-glow" data-ux-state="loading">
        {#each rowIndexes as row (row)}
          <div class="row g-3 align-items-center py-2 border-bottom">
            <div class="col-4"><div class="placeholder col-10"></div></div>
            <div class="col-3"><div class="placeholder col-8"></div></div>
            <div class="col-2"><div class="placeholder col-6"></div></div>
            <div class="col-3 text-end"><div class="placeholder col-5"></div></div>
          </div>
        {/each}
      </div>
    {/if}
  {:else if isEmpty}
    <!-- State 3: Empty state -->
    {#if emptyContent}
      {@render emptyContent()}
    {:else}
      <div class="empty py-5" data-ux-state="empty">
        <div class="empty-icon">
          <svg
            xmlns="http://www.w3.org/2000/svg"
            width="24"
            height="24"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="2"
            stroke-linecap="round"
            stroke-linejoin="round"
            aria-hidden="true"
            focusable="false"
            class="icon"
          >
            <path d="M12 3l8 4.5l0 9l-8 4.5l-8 -4.5l0 -9l8 -4.5" />
            <path d="M12 12l8 -4.5" />
            <path d="M12 12l0 9" />
            <path d="M12 12l-8 -4.5" />
          </svg>
        </div>
        <p class="empty-title">{emptyTitle}</p>
        <p class="empty-subtitle text-secondary">{emptySubtitle}</p>
        {#if emptyActionLabel && onEmptyAction}
          <div class="empty-action">
            <button type="button" class="btn btn-primary" onclick={onEmptyAction}>
              {emptyActionLabel}
            </button>
          </div>
        {/if}
      </div>
    {/if}
  {:else if populated}
    <!-- State 2: Populated -->
    {@render children?.()}
    {#if footer}
      {@render footer()}
    {/if}
  {/if}
</div>
