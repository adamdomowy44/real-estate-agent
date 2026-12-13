<script lang="ts">
  import type { StreamConnectionState } from '$lib/api/sse.svelte';

  interface Props {
    status: StreamConnectionState;
    streamPath?: string;
  }

  let { status, streamPath = '/items/events' }: Props = $props();
</script>

{#if status === 'connected'}
  <span class="status status-green" title={`Connected to ${streamPath} SSE stream`}>
    <span class="status-dot status-dot-animated"></span>
    Live
  </span>
{:else if status === 'connecting' || status === 'reconnecting'}
  <span class="status status-yellow" title={`Reconnecting to ${streamPath} SSE stream`}>
    <span class="status-dot status-dot-animated"></span>
    Reconnecting
  </span>
{:else}
  <span class="status status-red" title="SSE stream offline" data-ux-state="offline">
    <span class="status-dot"></span>
    Offline
  </span>
{/if}
