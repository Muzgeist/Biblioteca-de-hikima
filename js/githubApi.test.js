import { test } from 'node:test';
import assert from 'node:assert/strict';
import { listSkillFolders, fetchSkillFiles, fetchTextFile, fetchBinaryFile, RateLimitError } from './githubApi.js';

function fakeFetch(responses) {
  let call = 0;
  return async (url) => {
    const response = responses[call];
    call += 1;
    if (!response) throw new Error(`Unexpected extra fetch call to ${url}`);
    return response;
  };
}

function jsonResponse(body, { status = 200, headers = {} } = {}) {
  return {
    ok: status >= 200 && status < 300,
    status,
    headers: { get: (name) => headers[name.toLowerCase()] ?? null },
    json: async () => body,
    text: async () => JSON.stringify(body),
  };
}

function textResponse(body, { status = 200 } = {}) {
  return {
    ok: status >= 200 && status < 300,
    status,
    headers: { get: () => null },
    text: async () => body,
    arrayBuffer: async () => new TextEncoder().encode(body).buffer,
  };
}

test('listSkillFolders returns only directories', async () => {
  const fetchImpl = fakeFetch([
    jsonResponse([
      { name: 'moodle-ava-downloader', type: 'dir' },
      { name: 'README.md', type: 'file' },
    ]),
  ]);
  const folders = await listSkillFolders('Muzgeist', 'Biblioteca-de-hikima', 'skills', fetchImpl);
  assert.deepEqual(folders, ['moodle-ava-downloader']);
});

test('fetchSkillFiles returns the raw file list', async () => {
  const files = [
    { name: 'SKILL.md', type: 'file', download_url: 'https://raw.example/SKILL.md' },
  ];
  const fetchImpl = fakeFetch([jsonResponse(files)]);
  const result = await fetchSkillFiles('Muzgeist', 'Biblioteca-de-hikima', 'skills', 'moodle-ava-downloader', fetchImpl);
  assert.deepEqual(result, files);
});

test('fetchTextFile returns the response body as text', async () => {
  const fetchImpl = fakeFetch([textResponse('conteudo do arquivo')]);
  const text = await fetchTextFile('https://raw.example/SKILL.md', fetchImpl);
  assert.equal(text, 'conteudo do arquivo');
});

test('fetchBinaryFile returns an ArrayBuffer', async () => {
  const fetchImpl = fakeFetch([textResponse('bytes')]);
  const buffer = await fetchBinaryFile('https://raw.example/script.py', fetchImpl);
  assert.ok(buffer instanceof ArrayBuffer);
});

test('throws RateLimitError on 403 with exhausted quota', async () => {
  const fetchImpl = fakeFetch([
    jsonResponse({ message: 'rate limited' }, { status: 403, headers: { 'x-ratelimit-remaining': '0' } }),
  ]);
  await assert.rejects(
    () => listSkillFolders('Muzgeist', 'Biblioteca-de-hikima', 'skills', fetchImpl),
    RateLimitError,
  );
});
