export { default as ActionConfirm } from './ActionConfirm.svelte';
export { default as ConnectionBadge } from './ConnectionBadge.svelte';
export { default as DataView } from './DataView.svelte';
export { default as FormView } from './FormView.svelte';

export const UX_STATES = [
  'loading',
  'populated',
  'empty',
  'error',
  'destructive',
  'degraded',
  'offline'
] as const;

export type UxState = (typeof UX_STATES)[number];
