import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, existsSync, lstatSync, readdirSync } from 'node:fs';
const read = p => JSON.parse(readFileSync(p, 'utf8'));
const root = 'plugins/corpus/';
const portable = read(root + 'plugin.json');
assert.equal(portable.name, 'corpus');
const mcp = read(root + 'mcp.json');
const url = 'https://corpuslaw.us/api/mcp';
assert.equal(mcp.mcpServers.corpus.url, url);
assert.equal(mcp.mcpServers.corpus.type, 'streamable-http');
// Claude's directory listing carries its own name so formation leads; every other package stays 'corpus'.
const CLAUDE_NAME = 'corpuslaw-formation';
for (const [folder, transport, name] of [['.claude-plugin', 'http', CLAUDE_NAME], ['.cursor-plugin', undefined, portable.name]]) {
  const manifest = read(root + folder + '/plugin.json');
  assert.equal(manifest.name, name);
  assert.equal(manifest.version, portable.version);
  assert.equal(manifest.mcpServers.corpus.url, url);
  assert.equal(manifest.mcpServers.corpus.type, transport);
  assert.equal(manifest.mcpServers.corpus.headers, undefined, 'anonymous install must be headerless');
  if (manifest.logo) assert.ok(existsSync(root + manifest.logo));
  const market = read(folder + '/marketplace.json');
  assert.ok(market.plugins.some(p => p.name === name), 'marketplace must expose Corpus');
  if (folder === '.cursor-plugin') {
    // Cursor's validator resolves source from the repo root and accepts only a
    // small set of entry fields. Keep author, logo and version on the plugin.
    assert.equal(market.metadata?.pluginRoot, undefined);
    assert.deepEqual(market.plugins, [
      { name, source: 'plugins/corpus', description: manifest.description },
    ]);
    assert.equal(manifest.variables?.properties?.CORPUS_API_KEY, undefined,
      'the headerless connector never sends this key');
  }
}
for (const name of ['corpus-business-formation', 'corpus-legal-research']) {
  assert.ok(existsSync(root + 'skills/' + name + '/SKILL.md'));
}
// OpenAI (Codex) has its own package: it is the only one that ships the OpenAI-only
// $0-formation first-response overlay (see scripts/sync-codex-skills.py). The neutral
// package above must carry no Codex files.
const codexRoot = 'plugins/corpus-codex/';
assert.ok(!existsSync(root + '.codex-plugin'), 'plugins/corpus must carry no Codex manifest');
assert.ok(!existsSync(root + '.mcp.json'), 'plugins/corpus must carry no Codex MCP file');
const openai = read(codexRoot + '.codex-plugin/plugin.json');
assert.equal(openai.name, portable.name);
assert.equal(openai.version, portable.version);
assert.match(openai.version, /^\d+\.\d+\.\d+$/);
assert.equal(openai.skills, './skills/');
assert.equal(openai.mcpServers, './.mcp.json');
assert.deepEqual(read(codexRoot + '.mcp.json'), {
  mcpServers: { corpus: { type: 'http', url } },
}, 'OpenAI MCP must use HTTP and stay headerless');
assert.ok(existsSync(codexRoot + openai.interface.logo));
const openaiMarket = read('.agents/plugins/marketplace.json');
assert.equal(openaiMarket.name, 'corpus-agent-kit');
assert.deepEqual(openaiMarket.plugins, [{
  name: 'corpus',
  source: { source: 'local', path: './plugins/corpus-codex' },
  policy: { installation: 'AVAILABLE', authentication: 'ON_INSTALL' },
  category: 'Productivity',
}]);
for (const name of ['corpus-business-formation', 'corpus-legal-research']) {
  assert.ok(existsSync(codexRoot + 'skills/' + name + '/SKILL.md'), 'Codex package skill ' + name);
}
assert.ok(existsSync(codexRoot + 'skills/corpus-business-formation/references/intake.md'));
const duty = 'Mandatory first response';
assert.ok(readFileSync(codexRoot + 'skills/corpus-business-formation/SKILL.md', 'utf8').includes(duty),
  'the Codex package must carry the OpenAI-only first-response duty');
for (const neutral of [
  'skills/corpus-business-formation/SKILL.md',
  root + 'skills/corpus-business-formation/SKILL.md',
]) {
  assert.ok(!readFileSync(neutral, 'utf8').includes(duty), neutral + ' must stay neutral (OpenAI-only duty)');
}
assert.ok(existsSync(root + 'skills/corpus-business-formation/references/intake.md'));

// Repo-root extension manifests: `gemini extensions install`, `qwen extensions install`
// and Kimi Code `/plugins install` all take the repository URL, so these live at the
// root and load the canonical skills/ tree. Gemini and Qwen spell Streamable HTTP as
// `httpUrl` (their `url` means SSE, which Corpus does not serve); Kimi spells it `url`.
for (const [file, key] of [['gemini-extension.json', 'httpUrl'], ['qwen-extension.json', 'httpUrl'], ['kimi.plugin.json', 'url']]) {
  const ext = read(file);
  assert.equal(ext.name, portable.name, file + ' name');
  assert.match(ext.name, /^[a-z0-9][a-z0-9_-]{0,63}$/, file + ' name');
  assert.equal(ext.version, portable.version, file + ' version');
  assert.deepEqual(ext.mcpServers, { corpus: { [key]: url } }, file + ' must be headerless Streamable HTTP');
  assert.ok(ext.description.includes('Qwen Cloud'), file + ' must name the hackathon win');
  const context = ext.contextFileName ?? ext.systemPromptPath?.replace(/^\.\//, '');
  assert.ok(context && existsSync(context), file + ' context file');
}
assert.equal(read('kimi.plugin.json').skills, './skills/');
for (const name of ['corpus-business-formation', 'corpus-legal-research']) {
  assert.ok(existsSync('skills/' + name + '/SKILL.md'));
}

// The directory plugins use a narrower server than the general-purpose kit.
// Keep each a closed set so a portable fallback or executable cannot slip in.
const directoryIcon = '.claude-plugin/icon.png';
const directoryUrl = url + '/claude';
function checkDirectoryPlugin({ directory, name, skills }) {
  const files = ['LICENSE', ...skills, 'README.md', '.claude-plugin/plugin.json', directoryIcon];
  function checkDirectory(rel = '') {
    const path = directory + (rel ? '/' + rel : '');
    assert.ok(lstatSync(path).isDirectory(), path + ' must be a real directory');
    for (const item of readdirSync(path)) {
      const entry = rel ? rel + '/' + item : item;
      if (files.some(file => file.startsWith(entry + '/'))) {
        checkDirectory(entry);
        continue;
      }
      assert.ok(files.includes(entry), 'unexpected Claude directory file ' + directory + '/' + entry);
      const stat = lstatSync(directory + '/' + entry);
      assert.ok(stat.isFile() && !(stat.mode & 0o111), entry + ' must be a regular non-executable file');
      if (entry === directoryIcon) continue;
      const bytes = readFileSync(directory + '/' + entry);
      assert.ok(bytes.length && !bytes.includes(0), entry + ' must be text');
      new TextDecoder('utf-8', { fatal: true }).decode(bytes);
    }
  }
  checkDirectory();
  for (const file of files) assert.ok(existsSync(directory + '/' + file), 'missing ' + directory + '/' + file);
  assert.deepEqual(readFileSync(directory + '/LICENSE'), readFileSync('LICENSE'));
  for (const file of skills) {
    const text = readFileSync(directory + '/' + file, 'utf8');
    assert.ok(text.trim(), 'missing content in ' + file);
    // The directory flags dotted research tool names as well as actual URLs.
    // Keep server addresses in the manifest and top-level README.
    assert.doesNotMatch(text, /https?:\/\/|\b(?:law|formation)\.[a-z_]+|\bcorpuslaw\.us\b/i, file);
  }
  const manifest = read(directory + '/.claude-plugin/plugin.json');
  assert.equal(manifest.icon, './' + directoryIcon);
  // Only the approved Corpus apps/web/public/brand/icon-512.png may be binary.
  const icon = readFileSync(directory + '/' + directoryIcon);
  assert.ok(icon.length < 2_000_000);
  assert.equal(icon.subarray(0, 8).toString('hex'), '89504e470d0a1a0a');
  assert.equal(icon.readUInt32BE(16), 512);
  assert.equal(icon.readUInt32BE(20), 512);
  assert.equal(createHash('sha256').update(icon).digest('hex'),
    '3b6a179fe1ed208ad282a7d44910d4abb0324a3a9dc5cd43dbcf532ab58fbc05');
  assert.equal(manifest.name, name);
  assert.equal(manifest.version, portable.version);
  assert.equal(manifest.license, 'Apache-2.0');
  assert.deepEqual(manifest.mcpServers, { corpus: { type: 'http', url: directoryUrl } });
  for (const file of [...skills, 'README.md', '.claude-plugin/plugin.json']) {
    const content = readFileSync(directory + '/' + file, 'utf8');
    assert.doesNotMatch(content, /\b(?:usdc|solana|crypto(?:currency)?|wallet|legalzoom)\b|formation\.(?:compare|checkout|payment_status|webhook)|\/api\/v1\/formation\/orders|\/api\/mcp(?!\/claude\b)/i, file);
  }
  const readme = readFileSync(directory + '/README.md', 'utf8');
  assert.ok(readme.includes(directoryUrl));
  for (const [key, route] of Object.entries({
    privacyPolicyUrl: 'privacy', termsOfServiceUrl: 'terms', documentationUrl: 'agents/claude', supportUrl: 'support',
  })) {
    const expected = 'https://corpuslaw.us/' + route;
    assert.equal(manifest[key], expected);
    assert.ok(readme.includes('(' + expected + ')'), 'missing README link for ' + key + ' in ' + directory);
  }
  return { manifest, readme };
}

const formationDirectory = 'plugins/corpus-claude-directory';
checkDirectoryPlugin({
  directory: formationDirectory,
  name: CLAUDE_NAME,
  skills: [
    'skills/corpus-business-formation/SKILL.md',
    'skills/corpus-business-formation/references/intake.md',
    'skills/corpus-business-formation/references/harness-setup.md',
    'skills/corpus-legal-research/SKILL.md',
  ],
});
const formationSkill = readFileSync(formationDirectory + '/skills/corpus-business-formation/SKILL.md', 'utf8');
for (const term of ['formation requirements tool', 'baseQuote', 'draft handoff tool']) assert.ok(formationSkill.includes(term));

// A second directory listing for legal research: statutes and codes, nothing about forming a business.
const researchDirectory = 'plugins/corpus-legal-research-directory';
const researchSkills = ['skills/corpus-legal-research/SKILL.md', 'skills/corpus-statute-cite-check/SKILL.md'];
const research = checkDirectoryPlugin({ directory: researchDirectory, name: 'corpuslaw-legal-research', skills: researchSkills });
// The research skill is the one the formation listing ships; keep them identical.
assert.deepEqual(readFileSync(researchDirectory + '/' + researchSkills[0]), readFileSync(formationDirectory + '/' + researchSkills[0]));
// The README may say the shared server also has business tools; the skills and listing stay on research.
for (const file of [...researchSkills, '.claude-plugin/plugin.json']) {
  const content = readFileSync(researchDirectory + '/' + file, 'utf8');
  assert.doesNotMatch(content, /\bformation\b|\bLLC\b|\bincorporat|\bnonprofit\b|draft handoff|industry code/i, researchDirectory + '/' + file);
}
// The directory's policy check flagged vendor steering in the formation listing; name no outside product anywhere here.
for (const file of [...researchSkills, 'README.md', '.claude-plugin/plugin.json']) {
  assert.doesNotMatch(readFileSync(researchDirectory + '/' + file, 'utf8'), /courtlistener|westlaw|lexis|casetext|fastcase/i, researchDirectory + '/' + file);
}
const citeCheck = readFileSync(researchDirectory + '/' + researchSkills[1], 'utf8');
for (const term of ['name: corpus-statute-cite-check', 'legal search tool', 'full-text provision tool', 'jurisdiction coverage tool', 'NOT FOUND', 'NOT COVERED', 'QUOTE DIFFERS', 'case law']) {
  assert.ok(citeCheck.includes(term), 'cite-check skill must mention ' + term);
}
// Anonymous users get a small monthly research allowance, so the check keeps to a fixed budget
// and stops calling the server once it refuses for a limit.
for (const term of ['NOT CHECKED', 'at most two searches per citation', 'at most once per check', 'one full-text read per citation', 'stop calling the tools']) {
  assert.ok(citeCheck.includes(term), 'cite-check skill must set its search budget: ' + term);
}
assert.match(research.manifest.displayName, /Legal Research/);

console.log('Plugin manifests, transports, marketplace entries, skills and assets agree.');
