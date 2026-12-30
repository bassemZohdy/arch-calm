import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';

const root = join(import.meta.dirname, '..');
const read = path => readFileSync(path, 'utf8');
const manifest = JSON.parse(read(join(root, 'package.json')));
const cli = join(root, 'node_modules/@finos/calm-cli/dist/index.js');

test('a clean consumer can install the packed catalog offline', t => {
  if (process.env.GITHUB_REF_TYPE === 'tag') {
    assert.equal(process.env.GITHUB_REF_NAME, `v${manifest.version}`, 'Release tag must match package.json');
  }
  const service = mkdtempSync(join(tmpdir(), 'calm-consumer-'));
  t.after(() => rmSync(service, { recursive: true, force: true }));
  const run = (command, args, cwd = service) =>
    execFileSync(command, args, { cwd, encoding: 'utf8', stdio: 'pipe' });
  const calm = (...args) => run(process.execPath, [cli, ...args]);

  const output = run('npm', ['pack', '--offline', '--ignore-scripts', '--json',
    '--pack-destination', service], root);
  // npm 12 keys the result by package name; earlier releases return an array.
  const [pack] = Object.values(JSON.parse(output));
  const expected = ['package.json', 'LICENSE', 'README.md', 'priorities.json',
    'controls/README.md', 'patterns/README.md', 'standards/README.md'];
  for (const [dir, suffix] of Object.entries({
    controls: '.requirement.json', patterns: '.pattern.json', standards: '.standard.json'
  })) {
    const files = readdirSync(join(root, dir), { recursive: true })
      .filter(file => file.endsWith(suffix));
    assert.ok(files.length, `Missing ${dir}`);
    expected.push(...files.map(file => `${dir}/${file}`));
  }
  assert.deepEqual(pack.files.map(file => file.path).sort(), expected.sort());

  writeFileSync(join(service, 'package.json'), '{"private":true}');
  run('npm', ['install', '--offline', '--ignore-scripts', '--no-audit', '--no-fund',
    `./${pack.filename}`]);
  const catalog = join('node_modules', manifest.name);
  for (const file of expected.filter(file => file !== 'package.json')) {
    assert.equal(read(join(service, catalog, file)), read(join(root, file)), file);
  }

  const pattern = join(catalog, 'patterns/data/cache-aside.pattern.json');
  const model = 'service.architecture.json';
  calm('generate', '-p', pattern, '-o', model);
  calm('validate', '--strict', '-p', pattern, '-a', model);
  calm('docify', '-a', model, '-o', 'site');
  assert.match(read(join(service, 'site/docs/nodes/cache.md')), /cache/i);
  assert.match(read(join(service, 'site/docs/relationships/application-to-origin.md')), /origin/i);

  const invalid = JSON.parse(read(join(service, model)));
  invalid.nodes.pop();
  writeFileSync(join(service, model), JSON.stringify(invalid));
  assert.throws(() => calm('validate', '--strict', '-p', pattern, '-a', model),
    error => error.status === 1 && /minItems|fewer than|missing|not found/i.test(error.stdout + error.stderr));

  if (process.argv.includes('--retain')) {
    const archive = readFileSync(join(service, pack.filename));
    const digest = createHash('sha256').update(archive).digest('hex');
    const output = join(root, 'dist');
    mkdirSync(output, { recursive: true });
    writeFileSync(join(output, pack.filename), archive);
    writeFileSync(join(output, `${pack.filename}.sha256`), `${digest}  ${pack.filename}\n`);
    t.diagnostic(`Verified dist/${pack.filename} SHA-256 ${digest}`);
  }
});
