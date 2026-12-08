import { getApiBaseUrl } from '$lib/config';
import { protoState } from './proto.svelte';

export type ResourceEventType = 'created' | 'updated' | 'deleted' | 'heartbeat';

export interface ResourceEvent<T = unknown> {
  id: string;
  event: ResourceEventType;
  resource: string;
  timestamp: string;
  data: T | null;
  deleted_id: string | null;
}

export type StreamConnectionState = 'connecting' | 'connected' | 'reconnecting' | 'offline';

export interface ResourceStreamOptions<T> {
  onMutation?: (event: ResourceEvent<T>) => void;
  onEvent?: (event: ResourceEvent<T>) => void;
}

/**
 * SSR-safe reactive EventSource wrapper matching FastAPI CRUDRouter SSE (`GET /{resource}/events`).
 * Automatically reconnects with browser-managed `Last-Event-ID` and forwards DEV error scenarios
 * via `_proto_status` query parameters stripped by ScenarioMiddleware.
 */
export class ResourceStream<T = unknown> {
  status = $state<StreamConnectionState>('offline');
  lastEvent = $state<ResourceEvent<T> | null>(null);
  lastEventAt = $state<string | null>(null);

  private source: EventSource | null = null;
  private readonly path: string;
  private readonly options: ResourceStreamOptions<T>;

  constructor(path: string, options: ResourceStreamOptions<T> = {}) {
    this.path = path;
    this.options = options;
  }

  private buildUrl(): string {
    const base = `${getApiBaseUrl()}${this.path}`;
    if (
      import.meta.env.DEV &&
      ['401', '403', '500'].includes(protoState.scenario)
    ) {
      return `${base}?_proto_status=${encodeURIComponent(protoState.scenario)}`;
    }
    return base;
  }

  connect(): void {
    if (typeof window === 'undefined' || typeof EventSource === 'undefined') {
      return;
    }
    this.disconnect();
    this.status = 'connecting';

    const source = new EventSource(this.buildUrl());
    this.source = source;

    source.onopen = () => {
      this.status = 'connected';
    };

    source.onerror = () => {
      this.status = source.readyState === EventSource.CLOSED ? 'offline' : 'reconnecting';
    };

    const handleTypedEvent = (rawEvent: MessageEvent<string>) => {
      try {
        const parsed = JSON.parse(rawEvent.data) as ResourceEvent<T>;
        this.status = 'connected';
        this.lastEvent = parsed;
        this.lastEventAt = parsed.timestamp;
        this.options.onEvent?.(parsed);
        if (parsed.event !== 'heartbeat') {
          this.options.onMutation?.(parsed);
        }
      } catch {
        // Ignore malformed non-JSON frames
      }
    };

    source.addEventListener('heartbeat', handleTypedEvent as EventListener);
    source.addEventListener('created', handleTypedEvent as EventListener);
    source.addEventListener('updated', handleTypedEvent as EventListener);
    source.addEventListener('deleted', handleTypedEvent as EventListener);
  }

  disconnect(): void {
    if (this.source) {
      this.source.close();
      this.source = null;
    }
    this.status = 'offline';
  }
}
