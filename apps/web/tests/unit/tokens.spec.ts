import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test } from '@playwright/test';

/**
 * Design-token contract: every value in `apps/web/src/lib/theme/design-tokens.json` must appear
 * in the generated `src/lib/theme/tokens.css`. The CSS is produced by
 * `task tokens:sync` (tools/generate_tokens.py), so a mismatch means the UI silently drifted
 * from Szablon A.
 */
const here = dirname(fileURLToPath(import.meta.url));
const repoRoot = join(here, '..', '..', '..', '..');
const tokensPath = join(here, '..', '..', 'src', 'lib', 'theme', 'design-tokens.json');
const cssPath = join(here, '..', '..', 'src', 'lib', 'theme', 'tokens.css');

const kebab = (name: string) => name.replace(/([a-z0-9])([A-Z])/g, '$1-$2').toLowerCase();

function cssVariables(css: string): Map<string, string> {
  const map = new Map<string, string>();
  for (const match of css.matchAll(/(--rea-[a-z0-9-]+)\s*:\s*([^;]+);/g)) {
    map.set(match[1], match[2].trim());
  }
  return map;
}

test.describe('design tokens', () => {
  test.beforeEach(({}, testInfo) => {
    test.skip(testInfo.project.name !== 'desktop', 'token contract is viewport independent');
  });

  test('tokens.css exposes every colour from design-tokens.json', () => {
    const tokens = JSON.parse(readFileSync(tokensPath, 'utf8'));
    const css = readFileSync(cssPath, 'utf8');

    for (const [group, modes] of Object.entries(tokens.colors as Record<string, Record<string, string>>)) {
      const name = `--rea-color-${kebab(group)}`;
      for (const [mode, value] of Object.entries(modes)) {
        // Light values live in :root, dark ones in [data-bs-theme="dark"]; both must be present.
        expect(css, `${name} (${mode})`).toContain(`${name}: ${value};`);
      }
    }
  });

  test('touch target and typography match the JSON source', () => {
    const tokens = JSON.parse(readFileSync(tokensPath, 'utf8'));
    const variables = cssVariables(readFileSync(cssPath, 'utf8'));

    expect(variables.get('--rea-touch-target')).toBe(`${tokens.touchTargetPt}px`);
    expect(variables.get('--rea-font-family')).toBe(tokens.typography.fontFamily);
    expect(variables.get('--rea-text-display-size')).toBe(`${tokens.typography.display.size}px`);
    expect(variables.get('--rea-text-display-weight')).toBe(String(tokens.typography.display.weight));
  });
});
