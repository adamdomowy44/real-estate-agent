export type ProtoScenario =
  | 'normal'
  | 'slow'
  | 'empty'
  | '401'
  | '403'
  | '404'
  | '409'
  | '422'
  | '500';

class ProtoScenarioState {
  scenario = $state<ProtoScenario>('normal');
  delayMs = $state<number>(1200);
  errorField = $state<string>('slug');
  theme = $state<'light' | 'dark'>('light');

  setScenario(next: ProtoScenario): void {
    this.scenario = next;
  }

  setTheme(next: 'light' | 'dark'): void {
    this.theme = next;
    if (typeof document !== 'undefined') {
      document.documentElement.setAttribute('data-bs-theme', next);
    }
  }

  syncFromUrl(): void {
    if (!import.meta.env.DEV || typeof window === 'undefined') {
      return;
    }
    const params = new URLSearchParams(window.location.search);
    const sc = params.get('scenario') as ProtoScenario | null;
    if (sc && ['normal', 'slow', 'empty', '401', '403', '404', '409', '422', '500'].includes(sc)) {
      this.scenario = sc;
    }
    const delay = params.get('delay');
    if (delay && !Number.isNaN(Number(delay))) {
      this.delayMs = Number(delay);
    }
  }
}

export const protoState = new ProtoScenarioState();

/**
 * Returns X-Proto-* headers exclusively in DEV mode.
 * Vite eliminates this branch completely in production builds.
 */
export function buildProtoHeaders(): Record<string, string> {
  if (!import.meta.env.DEV || protoState.scenario === 'normal') {
    return {};
  }

  const headers: Record<string, string> = {
    'X-Proto-Scenario': protoState.scenario
  };

  if (protoState.scenario === 'slow' && protoState.delayMs > 0) {
    headers['X-Proto-Delay'] = String(protoState.delayMs);
  }

  if (protoState.scenario === '422' && protoState.errorField.trim()) {
    headers['X-Proto-Error-Field'] = protoState.errorField.trim();
  }

  return headers;
}
