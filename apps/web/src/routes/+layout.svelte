<script lang="ts">
  import { QueryClient, QueryClientProvider } from '@tanstack/svelte-query';
  import { onMount } from 'svelte';
  import '$lib/theme/tokens.css';
  import '../app.css';
  import { APP_CONFIG } from '$lib/config';
  import ToastHost from '$lib/components/ToastHost.svelte';
  import UxScenarioBar from '$lib/components/UxScenarioBar.svelte';

  let { children } = $props();

  const queryClient = new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
        refetchOnWindowFocus: false
      }
    }
  });

  // SSR-safe Tabler JS load (tabler.min.js touches document; load client-side only)
  onMount(() => {
    import('@tabler/core/dist/js/tabler.min.js');
  });
</script>

<QueryClientProvider client={queryClient}>
  <div class="page">
    <header class="navbar navbar-expand-md d-print-none">
      <div class="container-xl">
        <a href="/" class="navbar-brand navbar-brand-autodark d-none-navbar-horizontal pe-0 pe-md-3">
          <span class="fw-bold">{APP_CONFIG.name}</span>
        </a>
        <div class="navbar-nav flex-row order-md-last">
          <div class="nav-item">
            <span class="badge bg-azure-lt">OpenAPI 3.1 + Tabler 1.7.5</span>
          </div>
        </div>
      </div>
    </header>

    <div class="page-wrapper">
      {@render children()}

      <footer class="footer footer-transparent d-print-none">
        <div class="container-xl">
          <div class="row text-center align-items-center flex-row-reverse">
            <div class="col-12 col-lg-auto mt-3 mt-lg-0">
              <span class="text-secondary">{APP_CONFIG.name} — SvelteKit + FastAPI Contract-First</span>
            </div>
          </div>
        </div>
      </footer>
    </div>
  </div>

  <ToastHost />

  {#if import.meta.env.DEV}
    <UxScenarioBar />
  {/if}
</QueryClientProvider>
