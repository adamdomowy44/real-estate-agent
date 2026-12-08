export const APP_CONFIG = {
  name: 'Real Estate Agent',
  slug: 'real-estate-agent',
  description: 'Mobile-First PWA for Polish real-estate monitoring on MyFramework and Hermes Agent',
  defaultApiUrl: 'http://localhost:8000'
} as const;

export function getApiBaseUrl(): string {
  return (import.meta.env.VITE_API_BASE_URL as string | undefined)?.replace(/\/$/, '') || APP_CONFIG.defaultApiUrl;
}
