import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, readdirSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, dirname, join } from 'node:path';
import test from 'node:test';

const root = join(import.meta.dirname, '..');
const read = path => JSON.parse(readFileSync(join(root, path), 'utf8'));
const files = (directory, suffix) => readdirSync(join(root, directory), { recursive: true })
  .filter(path => path.endsWith(suffix)).map(path => join(directory, path));

test('schema filenames, identifiers and decorator references agree', () => {
  const schemas = new Set();
  for (const file of [...files('controls', '.requirement.json'), ...files('standards', '.standard.json')]) {
    const schema = read(file);
    assert.equal(schema.$id, basename(file), file);
    assert.ok(!schemas.has(schema.$id), `Duplicate schema ID: ${schema.$id}`);
    schemas.add(schema.$id);
  }
  for (const file of files('decorators', '.decorator.json')) {
    const instance = read(file);
    const schema = read(join(dirname(file), instance.$schema));
    assert.equal(schema.properties.type.const, instance.type, file);
    for (const target of instance.target) {
      const model = read(join(dirname(file), target));
      const ids = new Set([model, ...(model.nodes ?? []), ...(model.relationships ?? [])]
        .map(item => item['unique-id']));
      for (const id of instance['applies-to']) assert.ok(ids.has(id), `${file}: unknown ${id}`);
    }
  }
});

test('every pattern generates a conforming architecture', t => {
  const dir = mkdtempSync(join(tmpdir(), 'calm-patterns-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const cli = join(root, 'node_modules/@finos/calm-cli/dist/index.js');
  const calm = (...args) => execFileSync(process.execPath, [cli, ...args], { cwd: root, stdio: 'pipe' });
  const patterns = files('patterns', '.pattern.json');
  assert.ok(patterns.length > 0);
  for (const pattern of patterns) {
    const model = join(dir, basename(pattern, '.pattern.json') + '.architecture.json');
    calm('validate', '--strict', '-p', pattern);
    calm('generate', '-p', pattern, '-o', model);
    calm('validate', '--strict', '-p', pattern, '-a', model);
  }
  calm('validate', '--strict', '-p', 'patterns/data/cache-aside.pattern.json',
    '-a', 'decorators/examples/cache-aside.architecture.json');
  t.diagnostic(`Verified ${patterns.length} patterns and the extended example`);
});
