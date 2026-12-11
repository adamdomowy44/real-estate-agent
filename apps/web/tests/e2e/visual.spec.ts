import { expect, test, type Page } from '@playwright/test';

/**
 * Visual regression for the seven states (desktop reference).
 *
 * Data-dependent regions are masked: seed timestamps come from `datetime.now()` and the
 * SSE badge depends on the live stream, so both would make the baseline flaky. Layout,
 * typography, spacing and state-specific chrome stay under test.
 */
const STATES = ['normal', 'empty', 'slow', '500', '401', '409', '422'] as const;
async function selectScenario(page: Page, scenario: string) {
  await page.goto(`/?scenario=${scenario}`);
  await expect(
    page
      .locator('table tbody tr, .list-group-item, .empty-title, .placeholder-glow, [role="alert"]')
      .filter({ visible: true })
      .first(),
  ).toBeVisible({ timeout: scenario === 'slow' ? 3_000 : 25_000 });
}

test.describe('visual regression', () => {
  test.use({ viewport: { width: 1440, height: 900 } });

  for (const scenario of STATES) {
    test(`state ${scenario}`, async ({ page }) => {
      await selectScenario(page, scenario);
      await expect(page).toHaveScreenshot(`state-${scenario}.png`, {
        animations: 'disabled',
        maxDiffPixelRatio: 0.02,
        mask: [
          page.locator('.status'),
          page.locator('.table-responsive'),
          page.locator('.list-group'),
          page.locator('thead'),
        ],
      });
    });
  }
});
