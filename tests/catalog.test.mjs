import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, readdirSync, rmSync } from 'node:fs';
import { availableParallelism, tmpdir } from 'node:os';
import { basename, dirname, join } from 'node:path';
import test from 'node:test';
import { promisify } from 'node:util';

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

test('guides register every catalog entry once, without ID gaps', () => {
  const registries = [
    ['patterns/README.md', 'PAT', files('patterns', '.pattern.json')],
    ['standards/README.md', 'STD', files('standards', '.standard.json').filter(file => !file.includes('decorators'))],
    ['decorators/README.md', 'DEC', files('standards/decorators', '.standard.json')]
  ];
  for (const [guide, prefix, schemas] of registries) {
    const rows = [...readFileSync(join(root, guide), 'utf8')
      .matchAll(new RegExp(`^\\| \\[(${prefix}-\\d{3} [^\\]]+)\\]\\(([^)]+)\\)(?: \\| \\[Schema\\]\\(([^)]+)\\))?`, 'gm'))];
    const listed = rows.map(([, title, entry, schema]) => [join(dirname(guide), schema ?? entry), title]);
    assert.deepEqual(new Map(listed), new Map(listed.map(([file]) => [file, read(file).title])), guide);
    assert.deepEqual(listed.map(([file]) => file).sort(), schemas.sort(), guide);
    assert.deepEqual(rows.map(row => row[1].split(' ')[0]).sort(),
      rows.map((_, index) => `${prefix}-${String(index + 1).padStart(3, '0')}`), guide);
  }
});

test('document links and anchors resolve', () => {
  const guides = ['README.md', ...['controls', 'patterns', 'standards', 'decorators'].map(dir => `${dir}/README.md`)];
  const anchors = file => new Set([...readFileSync(join(root, file), 'utf8').matchAll(/^#+ (.+)$/gm)]
    .map(([, heading]) => heading.toLowerCase().replace(/[^\w\- ]/g, '').replaceAll(' ', '-')));
  for (const guide of guides) {
    for (const [, link] of readFileSync(join(root, guide), 'utf8').matchAll(/\]\((?!https?:)([^)]+)\)/g)) {
      const [path, anchor] = link.split('#');
      const target = path ? join(dirname(guide), path) : guide;
      assert.ok(existsSync(join(root, target)), `${guide}: missing ${link}`);
      if (anchor) assert.ok(anchors(target).has(anchor), `${guide}: unknown anchor ${link}`);
    }
  }
});

test('every pattern generates a conforming architecture', async t => {
  const dir = mkdtempSync(join(tmpdir(), 'calm-patterns-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const cli = join(root, 'node_modules/@finos/calm-cli/dist/index.js');
  const run = promisify(execFile);
  const calm = (...args) => run(process.execPath, [cli, ...args], { cwd: root });
  const patterns = files('patterns', '.pattern.json');
  assert.ok(patterns.length > 0);
  const queue = patterns.map(pattern => async () => {
    const model = join(dir, basename(pattern, '.pattern.json') + '.architecture.json');
    await calm('validate', '--strict', '-p', pattern);
    await calm('generate', '-p', pattern, '-o', model);
    await calm('validate', '--strict', '-p', pattern, '-a', model);
  });
  const examples = files('decorators/examples', '.architecture.json');
  for (const example of examples) {
    const name = basename(example, '.architecture.json') + '.pattern.json';
    queue.push(() => calm('validate', '--strict', '-p', patterns.find(file => basename(file) === name), '-a', example));
  }
  await Promise.all(Array.from({ length: availableParallelism() }, async () => {
    while (queue.length) await queue.shift()();
  }));
  t.diagnostic(`Verified ${patterns.length} patterns and ${examples.length} extended examples`);
});
