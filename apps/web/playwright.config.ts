import { defineConfig, devices } from '@playwright/test';

const WEB_PORT = 5173;
// Dedicated port so E2E never fights the DEV stack (or a stale uvicorn) for 8000.
const API_PORT = 8011;

/**
 * E2E runs against a self-contained prototype stack:
 * - FastAPI with APP_ENV=prototype + TinyDB (no PostgreSQL/Redis needed),
 * - Vite dev server with the UX Scenario Bar enabled.
 * `reuseExistingServer` keeps local runs fast when `task dev:up` already serves both.
 */
export default defineConfig({
  testDir: './tests/e2e',
  // Single worker: Vite compiles modules on demand, parallel cold starts made the state
  // assertions race the first compilation.
  fullyParallel: false,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 1 : 0,
  workers: 1,
  reporter: [['list'], ['html', { outputFolder: 'playwright-report', open: 'never' }]],
  timeout: 90_000,
  expect: {
    timeout: 25_000,
    toHaveScreenshot: { maxDiffPixelRatio: 0.02 },
  },
  use: {
    baseURL: `http://127.0.0.1:${WEB_PORT}`,
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'off',
  },
  projects: [
    {
      name: 'mobile',
      use: {
        ...devices['Desktop Chrome'],
        viewport: { width: 390, height: 844 },
        isMobile: true,
        hasTouch: true,
      },
    },
    {
      name: 'desktop',
      use: {
        ...devices['Desktop Chrome'],
        viewport: { width: 1440, height: 900 },
      },
    },
  ],
  webServer: [
    {
      command: `uv run --directory ../api --extra prototype python -m uvicorn real_estate_agent.main:app --host 127.0.0.1 --port ${API_PORT}`,
      url: `http://127.0.0.1:${API_PORT}/health`,
      // Always start our own prototype API: reusing a DEV stack made the state markers
      // depend on whatever backend happened to be running.
      reuseExistingServer: false,
      timeout: 180_000,
      env: {
        APP_ENV: 'prototype',
        DB_BACKEND: 'tinydb',
        DB_PATH: 'e2e_db.json',
      },
    },
    {
      command: `npm run dev -- --host 127.0.0.1 --port ${WEB_PORT} --mode e2e`,
      url: `http://127.0.0.1:${WEB_PORT}`,
      // Always start our own prototype API: reusing a DEV stack made the state markers
      // depend on whatever backend happened to be running.
      reuseExistingServer: false,
      timeout: 180_000,
      env: {
        VITE_API_BASE_URL: `http://127.0.0.1:${API_PORT}`,
      },
    },
  ],
});
