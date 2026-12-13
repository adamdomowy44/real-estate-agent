<script lang="ts">
  import { createMutation, createQuery, useQueryClient } from '@tanstack/svelte-query';
  import { onMount, tick } from 'svelte';
  import { protoState } from '$lib/api/proto.svelte';
  import { parseFastApiError } from '$lib/api/errors';
  import {
    itemsApi,
    type ItemCreatePayload,
    type ItemResponse,
    type ItemStatus
  } from '$lib/api/items';
  import { ResourceStream } from '$lib/api/sse.svelte';
  import { ActionConfirm, ConnectionBadge, DataView, FormView } from '$lib/components/ux';
  import { toastStore } from '$lib/stores/toasts.svelte';

  const queryClient = useQueryClient();

  const itemsStream = new ResourceStream<ItemResponse>('/items/events', {
    onMutation: (evt) => {
      queryClient.invalidateQueries({ queryKey: ['items'] });
      if (evt.event === 'created' && evt.data) {
        toastStore.push('Live update', `New item "${evt.data.title}" received via SSE.`, 'info');
      } else if (evt.event === 'updated' && evt.data) {
        toastStore.push('Live update', `Item "${evt.data.title}" updated via SSE.`, 'info');
      } else if (evt.event === 'deleted') {
        toastStore.push('Live update', 'An item was removed via SSE.', 'info');
      }
    }
  });

  onMount(() => {
    itemsStream.connect();
    return () => {
      itemsStream.disconnect();
    };
  });

  let searchInput = $state('');
  let statusFilter = $state<ItemStatus | ''>('');
  let sortField = $state<'title' | 'price' | 'status' | 'created_at'>('created_at');
  let sortOrder = $state<'asc' | 'desc'>('desc');
  let pageIndex = $state(0);
  const pageSize = 10;

  let formModalOpen = $state(false);
  let editingItem = $state<ItemResponse | null>(null);
  let deleteTarget = $state<ItemResponse | null>(null);

  let formSlug = $state('');
  let formTitle = $state('');
  let formSummary = $state('');
  let formPrice = $state('49.00');
  let formStatus = $state<ItemStatus>('published');
  let formFeatured = $state(false);

  let fieldErrors = $state<Record<string, string>>({});
  let formBannerError = $state<string | null>(null);

  const itemsQuery = createQuery(() => ({
    // protoState.scenario is part of the key so the UX Scenario Bar refetches the list
    // immediately (otherwise a prototype state change would need a manual refresh).
    queryKey: ['items', protoState.scenario, searchInput, statusFilter, sortField, sortOrder, pageIndex, pageSize],
    queryFn: () =>
      itemsApi.list({
        title_like: searchInput,
        status: statusFilter,
        _sort: sortField,
        _order: sortOrder,
        _start: pageIndex * pageSize,
        _limit: pageSize
      })
  }));

  const saveMutation = createMutation(() => ({
    mutationFn: async (payload: ItemCreatePayload) => {
      if (editingItem) {
        return itemsApi.patch(editingItem.id, payload);
      }
      return itemsApi.create(payload);
    },
    onSuccess: async (saved) => {
      formModalOpen = false;
      editingItem = null;
      fieldErrors = {};
      formBannerError = null;
      await queryClient.invalidateQueries({ queryKey: ['items'] });
      toastStore.push('Saved', `Item "${saved.title}" saved successfully.`, 'success');
    },
    onError: async (err) => {
      const parsed = parseFastApiError(err);
      fieldErrors = parsed.fieldErrors;
      formBannerError = parsed.formError;
      const firstInvalid = Object.keys(parsed.fieldErrors)[0];
      if (firstInvalid) {
        await tick();
        document.getElementById(`item-field-${firstInvalid}`)?.focus();
      }
    }
  }));

  const deleteMutation = createMutation(() => ({
    mutationFn: (id: string) => itemsApi.remove(id),
    onSuccess: async () => {
      const removedTitle = deleteTarget?.title ?? 'item';
      deleteTarget = null;
      await queryClient.invalidateQueries({ queryKey: ['items'] });
      toastStore.push('Deleted', `Removed "${removedTitle}".`, 'success');
    },
    onError: (err) => {
      const parsed = parseFastApiError(err);
      toastStore.push('Delete failed', parsed.formError ?? 'Could not delete item.', 'danger');
    }
  }));

  function openCreateModal(): void {
    editingItem = null;
    formSlug = '';
    formTitle = '';
    formSummary = '';
    formPrice = '49.00';
    formStatus = 'published';
    formFeatured = false;
    fieldErrors = {};
    formBannerError = null;
    formModalOpen = true;
  }

  function openEditModal(item: ItemResponse): void {
    editingItem = item;
    formSlug = item.slug;
    formTitle = item.title;
    formSummary = item.summary ?? '';
    formPrice = item.price;
    formStatus = item.status;
    formFeatured = item.featured;
    fieldErrors = {};
    formBannerError = null;
    formModalOpen = true;
  }

  function handleFormSubmit(event: SubmitEvent): void {
    event.preventDefault();
    fieldErrors = {};
    formBannerError = null;
    saveMutation.mutate({
      slug: formSlug.trim(),
      title: formTitle.trim(),
      summary: formSummary.trim() || null,
      price: formPrice.trim(),
      status: formStatus,
      featured: formFeatured
    });
  }

  function statusBadgeClass(status: ItemStatus): string {
    if (status === 'published') return 'status status-green';
    if (status === 'draft') return 'status status-yellow';
    return 'status status-secondary';
  }

  const totalCount = $derived(itemsQuery.data?.total ?? 0);
  const totalPages = $derived(Math.max(1, Math.ceil(totalCount / pageSize)));
  const listError = $derived(itemsQuery.isError ? parseFastApiError(itemsQuery.error) : null);
</script>

<div class="page-header d-print-none">
  <div class="container-xl">
    <div class="row g-2 align-items-center">
      <div class="col">
        <div class="page-pretitle">Catalog</div>
        <h2 class="page-title">Items</h2>
      </div>
      <div class="col-auto ms-auto d-print-none">
        <div class="btn-list align-items-center">
          <ConnectionBadge status={itemsStream.status} streamPath="/items/events" />
          <button type="button" class="btn btn-primary" onclick={openCreateModal}>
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
              <path d="M12 5l0 14" />
              <path d="M5 12l14 0" />
            </svg>
            New item
          </button>
        </div>
      </div>
    </div>
  </div>
</div>

<div class="page-body">
  <div class="container-xl">
    <DataView
      loading={itemsQuery.isPending}
      isEmpty={Boolean(itemsQuery.data && itemsQuery.data.items.length === 0)}
      populated={Boolean(itemsQuery.data && itemsQuery.data.items.length > 0)}
      error={listError}
      emptyTitle="No items found"
      emptySubtitle="Create your first item or adjust the active search and status filters."
      emptyActionLabel="Create first item"
      onRetry={() => itemsQuery.refetch()}
      onEmptyAction={openCreateModal}
    >
      {#snippet header()}
        <div class="row g-2 w-100 align-items-center">
          <div class="col-md-5">
            <div class="input-icon">
              <span class="input-icon-addon">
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
                  <path d="M10 10m-7 0a7 7 0 1 0 14 0a7 7 0 1 0 -14 0" />
                  <path d="M21 21l-6 -6" />
                </svg>
              </span>
              <input
                type="search"
                class="form-control"
                aria-label="Search items by title"
                placeholder="Search title..."
                bind:value={searchInput}
                oninput={() => (pageIndex = 0)}
              />
            </div>
          </div>
          <div class="col-md-3">
            <select
              class="form-select"
              aria-label="Filter by status"
              bind:value={statusFilter}
              onchange={() => (pageIndex = 0)}
            >
              <option value="">All statuses</option>
              <option value="published">Published</option>
              <option value="draft">Draft</option>
              <option value="archived">Archived</option>
            </select>
          </div>
          <div class="col-md-4 d-flex gap-2 justify-content-md-end">
            <select class="form-select w-auto" aria-label="Sort field" bind:value={sortField}>
              <option value="created_at">Created</option>
              <option value="title">Title</option>
              <option value="price">Price</option>
              <option value="status">Status</option>
            </select>
            <select class="form-select w-auto" aria-label="Sort order" bind:value={sortOrder}>
              <option value="desc">Desc</option>
              <option value="asc">Asc</option>
            </select>
          </div>
        </div>
      {/snippet}

      {#if itemsQuery.data}
        <!-- State 2a: Populated desktop table (>= 768px) -->
        <div class="table-responsive d-none d-md-block">
          <table class="table table-vcenter card-table">
            <thead>
              <tr>
                <th>Title &amp; Slug</th>
                <th>Status</th>
                <th class="text-end">Price</th>
                <th class="w-1">Actions</th>
              </tr>
            </thead>
            <tbody>
              {#each itemsQuery.data.items as item (item.id)}
                <tr>
                  <td>
                    <div class="fw-medium">
                      {item.title}
                      {#if item.featured}
                        <span class="badge bg-blue-lt ms-1">Featured</span>
                      {/if}
                    </div>
                    <div class="text-secondary small">
                      <code>{item.slug}</code>
                      {#if item.summary}
                        — {item.summary}
                      {/if}
                    </div>
                  </td>
                  <td>
                    <span class={statusBadgeClass(item.status)}>
                      <span class="status-dot"></span>
                      {item.status}
                    </span>
                  </td>
                  <td class="text-end font-monospace">{item.price}</td>
                  <td>
                    <div class="btn-list flex-nowrap">
                      <button
                        type="button"
                        class="btn btn-sm"
                        onclick={() => openEditModal(item)}
                      >
                        Edit
                      </button>
                      <button
                        type="button"
                        class="btn btn-sm btn-outline-danger"
                        onclick={() => (deleteTarget = item)}
                      >
                        Delete
                      </button>
                    </div>
                  </td>
                </tr>
              {/each}
            </tbody>
          </table>
        </div>

        <!-- State 2b: Populated mobile card list (< 768px, zero horizontal scroll) -->
        <div class="list-group list-group-flush d-md-none">
          {#each itemsQuery.data.items as item (item.id)}
            <div class="list-group-item">
              <div class="d-flex align-items-start justify-content-between gap-2 mb-1">
                <div class="fw-medium">
                  {item.title}
                  {#if item.featured}
                    <span class="badge bg-blue-lt ms-1">Featured</span>
                  {/if}
                </div>
                <span class="font-monospace fw-semibold text-nowrap">{item.price}</span>
              </div>
              <div class="text-secondary small mb-2">
                <code>{item.slug}</code>
                {#if item.summary}
                  <div class="mt-1">{item.summary}</div>
                {/if}
              </div>
              <div class="d-flex align-items-center justify-content-between gap-2">
                <span class={statusBadgeClass(item.status)}>
                  <span class="status-dot"></span>
                  {item.status}
                </span>
                <div class="btn-list flex-nowrap">
                  <button
                    type="button"
                    class="btn btn-sm"
                    onclick={() => openEditModal(item)}
                  >
                    Edit
                  </button>
                  <button
                    type="button"
                    class="btn btn-sm btn-outline-danger"
                    onclick={() => (deleteTarget = item)}
                  >
                    Delete
                  </button>
                </div>
              </div>
            </div>
          {/each}
        </div>
      {/if}

      {#snippet footer()}
        <div class="card-footer d-flex align-items-center">
          <p class="m-0 text-secondary">
            Showing <span>{pageIndex * pageSize + 1}</span> to
            <span>{Math.min((pageIndex + 1) * pageSize, totalCount)}</span> of
            <span>{totalCount}</span> entries
          </p>
          <ul class="pagination m-0 ms-auto">
            <li class="page-item" class:disabled={pageIndex === 0}>
              <button
                type="button"
                class="page-link"
                disabled={pageIndex === 0}
                onclick={() => (pageIndex = Math.max(0, pageIndex - 1))}
              >
                Prev
              </button>
            </li>
            <li class="page-item active">
              <span class="page-link">{pageIndex + 1} / {totalPages}</span>
            </li>
            <li class="page-item" class:disabled={pageIndex + 1 >= totalPages}>
              <button
                type="button"
                class="page-link"
                disabled={pageIndex + 1 >= totalPages}
                onclick={() => (pageIndex = Math.min(totalPages - 1, pageIndex + 1))}
              >
                Next
              </button>
            </li>
          </ul>
        </div>
      {/snippet}
    </DataView>
  </div>
</div>

<FormView
  open={formModalOpen}
  title={editingItem ? 'Edit item' : 'Create new item'}
  submitLabel={editingItem ? 'Save changes' : 'Create item'}
  submitting={saveMutation.isPending}
  bannerError={formBannerError}
  onClose={() => (formModalOpen = false)}
  onSubmit={handleFormSubmit}
>
  <div class="row g-3">
    <div class="col-md-6">
      <label class="form-label required" for="item-field-title">Title</label>
      <input
        id="item-field-title"
        type="text"
        class="form-control"
        class:is-invalid={Boolean(fieldErrors.title)}
        aria-invalid={Boolean(fieldErrors.title)}
        aria-describedby={fieldErrors.title ? 'item-feedback-title' : undefined}
        bind:value={formTitle}
        placeholder="Tabler Starter Kit"
        required
      />
      {#if fieldErrors.title}
        <div class="invalid-feedback" id="item-feedback-title">{fieldErrors.title}</div>
      {/if}
    </div>

    <div class="col-md-6">
      <label class="form-label required" for="item-field-slug">Slug</label>
      <input
        id="item-field-slug"
        type="text"
        class="form-control"
        class:is-invalid={Boolean(fieldErrors.slug)}
        aria-invalid={Boolean(fieldErrors.slug)}
        aria-describedby={fieldErrors.slug ? 'item-feedback-slug' : 'item-hint-slug'}
        bind:value={formSlug}
        placeholder="tabler-starter-kit"
        required
      />
      {#if fieldErrors.slug}
        <div class="invalid-feedback" id="item-feedback-slug">{fieldErrors.slug}</div>
      {:else}
        <small class="form-hint" id="item-hint-slug">
          Lowercase letters, digits, and hyphens (3–40 chars).
        </small>
      {/if}
    </div>

    <div class="col-12">
      <label class="form-label" for="item-field-summary">Summary</label>
      <textarea
        id="item-field-summary"
        rows="3"
        class="form-control"
        class:is-invalid={Boolean(fieldErrors.summary)}
        aria-invalid={Boolean(fieldErrors.summary)}
        aria-describedby={fieldErrors.summary ? 'item-feedback-summary' : undefined}
        bind:value={formSummary}
        placeholder="Optional short description"
      ></textarea>
      {#if fieldErrors.summary}
        <div class="invalid-feedback" id="item-feedback-summary">{fieldErrors.summary}</div>
      {/if}
    </div>

    <div class="col-md-4">
      <label class="form-label required" for="item-field-price">Price</label>
      <input
        id="item-field-price"
        type="text"
        inputmode="decimal"
        class="form-control"
        class:is-invalid={Boolean(fieldErrors.price)}
        aria-invalid={Boolean(fieldErrors.price)}
        aria-describedby={fieldErrors.price ? 'item-feedback-price' : undefined}
        bind:value={formPrice}
        placeholder="99.00"
        required
      />
      {#if fieldErrors.price}
        <div class="invalid-feedback" id="item-feedback-price">{fieldErrors.price}</div>
      {/if}
    </div>

    <div class="col-md-4">
      <label class="form-label" for="item-field-status">Status</label>
      <select id="item-field-status" class="form-select" bind:value={formStatus}>
        <option value="published">Published</option>
        <option value="draft">Draft</option>
        <option value="archived">Archived</option>
      </select>
    </div>

    <div class="col-md-4 d-flex align-items-end pb-1">
      <label class="form-check form-switch mb-0">
        <input class="form-check-input" type="checkbox" bind:checked={formFeatured} />
        <span class="form-check-label">Featured</span>
      </label>
    </div>
  </div>
</FormView>

<ActionConfirm
  open={Boolean(deleteTarget)}
  title="Delete item?"
  confirmLabel="Delete"
  pending={deleteMutation.isPending}
  onCancel={() => (deleteTarget = null)}
  onConfirm={() => deleteTarget && deleteMutation.mutate(deleteTarget.id)}
>
  Remove <strong>{deleteTarget?.title}</strong>? This action cannot be undone.
</ActionConfirm>
