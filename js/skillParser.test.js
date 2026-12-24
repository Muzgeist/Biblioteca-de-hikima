import { test } from 'node:test';
import assert from 'node:assert/strict';
import { parseSkillMarkdown } from './skillParser.js';

test('parses frontmatter fields and body', () => {
  const input = `---
nome: Teste
descricao: Uma skill de teste
tags: [a, b, c]
arquivos: [x.py, y.py]
---

## Corpo
Texto aqui.`;
  const { frontmatter, body } = parseSkillMarkdown(input);
  assert.equal(frontmatter.nome, 'Teste');
  assert.equal(frontmatter.descricao, 'Uma skill de teste');
  assert.deepEqual(frontmatter.tags, ['a', 'b', 'c']);
  assert.deepEqual(frontmatter.arquivos, ['x.py', 'y.py']);
  assert.equal(body, '## Corpo\nTexto aqui.');
});

test('returns empty frontmatter when no frontmatter block exists', () => {
  const input = '# Só corpo, sem frontmatter';
  const { frontmatter, body } = parseSkillMarkdown(input);
  assert.deepEqual(frontmatter, {});
  assert.equal(body, input);
});

test('handles a frontmatter field with no list brackets as a plain string', () => {
  const input = `---
nome: Simples
---
corpo`;
  const { frontmatter } = parseSkillMarkdown(input);
  assert.equal(frontmatter.nome, 'Simples');
});
