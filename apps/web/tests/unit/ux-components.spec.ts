import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, test } from '@playwright/test';

/**
 * Shared 7-UX-state components contract (L-06 / ADR-Unity-007).
 *
 * Ensures every mandatory state declared in `OpenPencil/screen-map.json` is provided by
 * reusable components under `src/lib/components/ux/` with required ARIA semantics.
 */
const here = dirname(fileURLToPath(import.meta.url));
const repoRoot = join(here, '..', '..', '..', '..');
const uxDir = join(here, '..', '..', 'src', 'lib', 'components', 'ux');
const screenMapPath = join(repoRoot, 'OpenPencil', 'screen-map.json');

test.describe('shared 7-state UX components (L-06)', () => {
  test.beforeEach(({}, testInfo) => {
    test.skip(testInfo.project.name !== 'desktop', 'component contract is viewport independent');
  });

  test('barrel exports cover all seven mandatory UX states from screen-map.json', () => {
    const screenMap = JSON.parse(readFileSync(screenMapPath, 'utf8')) as { states: string[] };
    const barrel = readFileSync(join(uxDir, 'index.ts'), 'utf8');

    for (const component of ['DataView', 'FormView', 'ActionConfirm', 'ConnectionBadge']) {
      expect(barrel).toContain(component);
    }
    for (const state of screenMap.states) {
      expect(barrel, `UX_STATES includes ${state}`).toContain(`'${state}'`);
    }
  });

  test('DataView, FormView, ActionConfirm and ConnectionBadge expose required ARIA markers', () => {
    const dataView = readFileSync(join(uxDir, 'DataView.svelte'), 'utf8');
    const formView = readFileSync(join(uxDir, 'FormView.svelte'), 'utf8');
    const actionConfirm = readFileSync(join(uxDir, 'ActionConfirm.svelte'), 'utf8');
    const connectionBadge = readFileSync(join(uxDir, 'ConnectionBadge.svelte'), 'utf8');

    expect(dataView).toContain('data-ux-state="loading"');
    expect(dataView).toContain('data-ux-state="empty"');
    expect(dataView).toContain('data-ux-state="error"');
    expect(dataView).toContain('data-ux-state="degraded"');
    expect(dataView).toContain('data-ux-state="offline"');
    expect(dataView).toContain('role="alert"');
    expect(dataView).toContain('role="status"');

    expect(formView).toContain('role="dialog"');
    expect(formView).toContain('aria-modal="true"');
    expect(formView).toContain('modal-fullscreen-sm-down');

    expect(actionConfirm).toContain('data-ux-state="destructive"');
    expect(actionConfirm).toContain('role="dialog"');
    expect(actionConfirm).toContain('aria-modal="true"');

    expect(connectionBadge).toContain('title="SSE stream offline"');
  });
});
