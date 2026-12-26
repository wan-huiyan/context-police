// `render_treatment_report.py --json-out` writes the same facts as the HTML recap, and never a skill's text.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdtempSync, mkdirSync, writeFileSync, readFileSync, rmSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';

const script = join(dirname(fileURLToPath(import.meta.url)), '..', 'scripts', 'render_treatment_report.py');

function run(...extra) {
  const dir = mkdtempSync(join(tmpdir(), 'receipt-'));
  for (const name of ['alpha', 'beta', 'gamma']) {
    mkdirSync(join(dir, 'skills', name), { recursive: true });
    writeFileSync(join(dir, 'skills', name, 'SKILL.md'), `---\nname: ${name}\n---\nSECRET BODY of ${name}\n`);
  }
  writeFileSync(join(dir, 'settings.json'), JSON.stringify({ skillOverrides: { beta: 'off' }, env: { TOKEN: 'SECRET VALUE' } }));
  const args = ['--settings', join(dir, 'settings.json'), '--skills-dir', join(dir, 'skills'), '--out', join(dir, 'r.html')];
  const r = spawnSync('python3', [script, ...args, ...extra.map((a) => a.replace('DIR', dir))], { encoding: 'utf8' });
  assert.equal(r.status, 0, r.stderr);
  return dir;
}

test('--json-out: counts and lists match the settings, and no skill text or setting value is copied', () => {
  const dir = run('--json-out', 'DIR/r.json');
  const raw = readFileSync(join(dir, 'r.json'), 'utf8');
  const j = JSON.parse(raw);
  assert.deepEqual([j.summary.total_skills, j.summary.off_skills, j.summary.on_skills], [3, 1, 2]);
  assert.deepEqual([j.decisions.off, j.decisions.on], [['beta'], ['alpha', 'gamma']]);
  assert.doesNotMatch(raw, /SECRET/);
  rmSync(dir, { recursive: true });
});

test('without --json-out only the HTML is written', () => {
  const dir = run();
  assert.equal(existsSync(join(dir, 'r.html')), true);
  assert.equal(existsSync(join(dir, 'r.json')), false);
  rmSync(dir, { recursive: true });
});

test('the Before and After bars both count skills that are on', () => {
  const dir = run();
  const html = readFileSync(join(dir, 'r.html'), 'utf8');
  assert.match(html, /data-f="all"><\/div><\/div><div class="amt">3 on<\/div>/);
  assert.match(html, /style="width:67%" data-f="on"><\/div><\/div><div class="amt">2 on<\/div>/);
  rmSync(dir, { recursive: true });
});
