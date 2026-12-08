<script lang="ts">
  import { useQueryClient } from '@tanstack/svelte-query';
  import { onMount } from 'svelte';
  import { protoState, type ProtoScenario } from '$lib/api/proto.svelte';

  const queryClient = useQueryClient();

  const scenarios: Array<{ value: ProtoScenario; label: string }> = [
    { value: 'normal', label: 'Normal (TinyDB)' },
    { value: 'empty', label: 'Empty (0 items)' },
    { value: 'slow', label: 'Slow (1200ms)' },
    { value: '422', label: 'Validation (422)' },
    { value: '409', label: 'Conflict (409)' },
    { value: '401', label: 'Unauthorized (401)' },
    { value: '500', label: 'Server Error (500)' }
  ];

  onMount(() => {
    protoState.syncFromUrl();
    if (protoState.scenario !== 'normal') {
      queryClient.invalidateQueries();
    }
  });

  function handleScenarioChange(event: Event): void {
    const select = event.currentTarget as HTMLSelectElement;
    protoState.setScenario(select.value as ProtoScenario);
    queryClient.invalidateQueries();
  }

  function toggleTheme(): void {
    protoState.setTheme(protoState.theme === 'light' ? 'dark' : 'light');
  }
</script>

<div
  class="position-fixed bottom-0 start-0 p-3 pwa-safe-bottom d-print-none"
  style="z-index: 1080; padding-bottom: calc(1rem + env(safe-area-inset-bottom, 0px));"
>
  <div class="card card-sm shadow-sm border-primary">
    <div class="card-body py-2 px-3">
      <div class="d-flex flex-wrap align-items-center gap-2">
        <span class="badge bg-primary-lt">UX Prototype Mode</span>
        <label class="visually-hidden" for="ux-scenario-select">Prototype Scenario</label>
        <select
          id="ux-scenario-select"
          class="form-select form-select-sm w-auto"
          value={protoState.scenario}
          onchange={handleScenarioChange}
        >
          {#each scenarios as option}
            <option value={option.value}>{option.label}</option>
          {/each}
        </select>
        {#if protoState.scenario === '422'}
          <label class="visually-hidden" for="ux-error-field">422 target field</label>
          <input
            id="ux-error-field"
            type="text"
            class="form-control form-control-sm"
            style="width: 110px;"
            bind:value={protoState.errorField}
            placeholder="field"
          />
        {/if}
        <button type="button" class="btn btn-sm btn-outline-secondary" onclick={toggleTheme}>
          Theme: {protoState.theme}
        </button>
      </div>
    </div>
  </div>
</div>
