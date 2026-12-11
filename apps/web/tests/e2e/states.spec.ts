import AxeBuilder from '@axe-core/playwright';
import { expect, test, type Page } from '@playwright/test';

/**
 * Seven UX states of the `/` screen.
 *
 * The state is requested through the prototype channel: `?scenario=...` is picked up by the
 * Scenario Bar on mount, the API wrappers send `X-Proto-*`, and the FastAPI
 * ScenarioMiddleware answers with a delay, an empty payload or an HTTP error.
 */
const STATES = [
  { scenario: 'normal', name: 'populated', marker: 'table tbody tr, .list-group-item' },
  { scenario: 'empty', name: 'empty', marker: '.empty-title' },
  { scenario: 'slow', name: 'loading', marker: '.placeholder-glow' },
  { scenario: '500', name: 'error', marker: '[role="alert"].alert-danger' },
  { scenario: '401', name: 'unauthorized', marker: '[role="alert"].alert-danger' },
  { scenario: '409', name: 'conflict', marker: '[role="alert"].alert-danger' },
  { scenario: '422', name: 'validation', marker: '[role="alert"].alert-danger' },
] as const;

const markerLocator = (page: Page, marker: string) =>
  page.locator(marker).filter({ visible: true }).first();

async function openState(page: Page, scenario: string) {
  await page.goto(`/?scenario=${scenario}`);
}

test.describe('UX states', () => {
  for (const state of STATES) {
    test(`state ${state.name} renders its marker`, async ({ page }) => {
      await openState(page, state.scenario);
      await expect(markerLocator(page, state.marker)).toBeVisible();
    });

    test(`state ${state.name} has no serious or critical axe violations`, async ({ page }) => {
      await openState(page, state.scenario);
      await expect(markerLocator(page, state.marker)).toBeVisible();
      const results = await new AxeBuilder({ page })
        .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'])
        .analyze();
      const blocking = results.violations.filter(
        (violation) => violation.impact === 'serious' || violation.impact === 'critical',
      );
      expect(
        blocking.map((violation) => `${violation.id}: ${violation.nodes.length} node(s)`),
      ).toEqual([]);
    });
  }

  test('scenario bar switches the list to the empty state', async ({ page }) => {
    await page.goto('/');
    await expect(markerLocator(page, 'table tbody tr, .list-group-item')).toBeVisible();
    await expect(page.locator('#ux-scenario-select')).toHaveValue('normal');
    await page.selectOption('#ux-scenario-select', 'empty');
    await expect(markerLocator(page, '.empty-title')).toBeVisible();
  });

  test('offline badge appears when the SSE stream cannot connect', async ({ page }) => {
    await page.route('**/items/events', (route) => route.abort());
    await page.goto('/');
    await expect(page.locator('.status-red[title="SSE stream offline"]')).toBeVisible();
  });
});
