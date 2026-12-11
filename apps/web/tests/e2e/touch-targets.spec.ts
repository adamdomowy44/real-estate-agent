import { expect, test } from '@playwright/test';

/**
 * Touch-target audit: every interactive control on the mobile viewport must be at least
 * 48x48 CSS pixels (project-wide UX rule; Szablon A design tokens use touchTargetPt 48).
 */
const MIN_TARGET = 48;

test.describe('touch targets', () => {
  test.use({ viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true });

  test.beforeEach(({}, testInfo) => {
    test.skip(testInfo.project.name !== 'mobile', 'touch targets are audited on the mobile project only');
  });

  test('interactive controls meet 48x48 on the populated screen', async ({ page }) => {
    await page.goto('/?scenario=normal');
    await expect(
      page.locator('table tbody tr, .list-group-item').filter({ visible: true }).first(),
    ).toBeVisible();

    const boxes = await page
      .locator('a[href], button, [role="button"], input:not([type="hidden"]), select, textarea')
      .evaluateAll((elements) =>
        elements
          .filter((element) => {
            const style = window.getComputedStyle(element);
            const rect = element.getBoundingClientRect();
            return (
              style.visibility !== 'hidden' &&
              style.display !== 'none' &&
              rect.width > 0 &&
              rect.height > 0 &&
              !element.hasAttribute('disabled')
            );
          })
          .map((element) => {
            const rect = element.getBoundingClientRect();
            const label =
              element.getAttribute('aria-label') ||
              element.textContent?.trim().slice(0, 40) ||
              element.tagName.toLowerCase();
            return { label, width: Math.round(rect.width), height: Math.round(rect.height) };
          }),
      );

    const tooSmall = boxes.filter(
      (box) => box.width < MIN_TARGET || box.height < MIN_TARGET,
    );

    expect(
      tooSmall.map((box) => `${box.label} (${box.width}x${box.height})`),
      `elements below ${MIN_TARGET}x${MIN_TARGET}`,
    ).toEqual([]);
  });
});
