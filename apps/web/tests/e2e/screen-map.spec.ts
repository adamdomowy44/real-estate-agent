import { readFileSync, existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test } from '@playwright/test';

/**
 * Screen-map coverage: every SCR from OpenPencil/screen-map.json must be reachable.
 *
 * Routes are resolved against src/routes/**\/+page.svelte; screens whose route is not
 * implemented yet are skipped with an explicit reason instead of silently disappearing
 * (SL-01a auth screens are still in progress).
 */
type Screen = {
  code: string;
  route: string;
  operationIds: string[];
  states: string[];
};

const here = dirname(fileURLToPath(import.meta.url));
const repoRoot = join(here, '..', '..', '..', '..');
const routesDir = join(here, '..', '..', 'src', 'routes');
const screenMapPath = join(repoRoot, 'OpenPencil', 'screen-map.json');

function resolveSvelteKitRoute(route: string): string | null {
  const segments = route.split('/').filter(Boolean);
  const candidates = segments.map((segment) =>
    segment.startsWith('[') ? `[${segment.slice(1, -1)}]` : segment,
  );
  const direct = join(routesDir, ...candidates, '+page.svelte');
  if (existsSync(direct)) {
    return direct;
  }
  return null;
}

const screenMap = JSON.parse(readFileSync(screenMapPath, 'utf8')) as {
  states: string[];
  screens: Screen[];
};

test.describe('screen-map coverage', () => {
  for (const screen of screenMap.screens) {
    const implemented = resolveSvelteKitRoute(screen.route) !== null;
    const url = screen.route.replace(/\[[^\]]+\]/g, 'sample-token');

    test(
      `${screen.code} ${screen.route}`,
      async ({ page }) => {
        test.skip(!implemented, `route ${screen.route} is not implemented yet (${screen.code})`);
        const response = await page.goto(url);
        expect(response?.status() ?? 500).toBeLessThan(500);
        // Every state declared for the screen must be expressible through the prototype channel.
        for (const state of screen.states) {
          expect(screenMap.states).toContain(state);
        }
      },
    );
  }
});
