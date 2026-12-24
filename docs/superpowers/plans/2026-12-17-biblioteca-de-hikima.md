# Biblioteca de Hikima Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. **Exception:** Task 1 and Task 7 contain steps that require the human partner to act on github.com or in their own browser — whoever executes this plan must pause and ask the user to perform those specific steps rather than attempting them via Bash.

**Goal:** Publish a static, zero-backend personal website on GitHub Pages that lists downloadable "skill" packages (tutorial + ready-to-run tools) a user can grab and attach to any AI chat — styled in a distinctive "ink, parchment, iron and blood" identity tied to the user's own mythology (Hikima, goddess of rules/mind/creativity), not a generic template look.

**Architecture:** Vanilla HTML/CSS/JS site with no build step. On load, `js/app.js` calls the public GitHub REST API to discover folders under `skills/`, reads each folder's `SKILL.md` (YAML-ish front-matter + markdown body), and renders cards ("tomes") with text search, tag-chip filtering, a detail view, and a client-side-generated `.zip` download per skill.

**Tech Stack:** Vanilla JS (ES modules), `marked` and `JSZip` via CDN for the browser, Google Fonts (`IM Fell English`, `Work Sans`) via CDN, Node's built-in test runner (`node --test`) for the two pure-logic modules, Python 3 + `requests` + `beautifulsoup4` for the first migrated skill's tools, GitHub Pages for hosting.

**Spec:** `docs/superpowers/specs/2026-12-17-biblioteca-de-hikima-design.md`

## Global Constraints

- GitHub account/owner: `Muzgeist`. Repository name: exactly `Biblioteca-de-hikima` (capital B — this is the real, already-created repo; casing matters for the GitHub Pages URL path).
- Remote uses SSH (`git@github.com:Muzgeist/Biblioteca-de-hikima.git`) — already configured, already pushed once (Task 1's repo-creation and first push already happened in conversation; this plan's Task 1 reflects what's left: scaffold files + `.nojekyll` + Pages already enabled by the user).
- No JS framework, no bundler, no npm dependencies for the site itself — only CDN scripts (`marked`, `JSZip`) and CDN fonts (Google Fonts) loaded from tags in `index.html`.
- **Never hardcode values that belong in one place.** `GITHUB_OWNER`, `GITHUB_REPO`, `SKILLS_FOLDER`, `SKILL_FILE_NAME` live only in `js/config.js` and are imported everywhere they're needed — `js/githubApi.js` itself stays generic (takes these as parameters, never references the literal strings internally).
- File layout separates concerns: `css/` for styles, `js/` for scripts, `skills/` for skill packages. Nothing but `index.html` lives loose at the repo root (plus the standard dotfiles/`README.md`/`package.json`).
- No automated DOM/browser tests (per spec, this is a single-user personal tool). Only the two pure-logic JS modules (`js/skillParser.js`, `js/githubApi.js`) get `node --test` coverage.
- `package.json` must set `"type": "module"` so Node treats all `.js` files as ES modules, matching what browsers already do via `<script type="module">`.
- Every GitHub API call in `js/githubApi.js` must accept an injectable `fetchImpl` parameter (default `fetch`) so tests never hit the network.
- **Visual identity (binding on every CSS/HTML task):** dark ink background as the page's resting state (not a "dark mode toggle" — the only state); skill cards are parchment-toned "tomes" with a hairline iron border, a single blood-red hairline across the top, and one small brass corner bracket — never a rounded white card with a drop shadow. Display headings use the `IM Fell English` typeface; body/UI text uses `Work Sans`. Red (`--blood-bright`) is reserved for interactive/live states only (focus, hover, the zip button) — never a fill color for static surfaces. Copy may lean into Hikima's voice in headers/subtitles/empty-states, but action labels (buttons) and error messages stay literal and unambiguous about what happened — see Task 5's copy table.

---

### Task 1: Scaffold project files

The repository already exists on GitHub (`Muzgeist/Biblioteca-de-hikima`), the SSH remote is already configured, an initial push (spec + plan docs) already happened, and GitHub Pages is already enabled (source: branch `main`, folder `/`). This task only adds the remaining scaffold files.

**Files:**
- Create: `.nojekyll`
- Create: `.gitignore`
- Create: `package.json`
- Create: `README.md`
- Create: `js/config.js`

**Interfaces:**
- Produces: `GITHUB_OWNER`, `GITHUB_REPO`, `SKILLS_FOLDER`, `SKILL_FILE_NAME` constants exported from `js/config.js`, consumed by `js/app.js` in Task 5 and indirectly by how Task 3's generic functions get called.

- [ ] **Step 1: Create `.nojekyll`** (empty file — its mere presence stops GitHub Pages' Jekyll processor from mangling `SKILL.md` front-matter or any `{{ }}`/`{% %}`-looking code sample)

```
```

- [ ] **Step 2: Create `.gitignore`**

```
__pycache__/
*.pyc
node_modules/
.DS_Store
```

- [ ] **Step 3: Create `package.json`**

```json
{
  "name": "biblioteca-de-hikima",
  "private": true,
  "type": "module",
  "description": "Vitrine pessoal de skills para IA: pacotes com tutorial + ferramentas prontas para usar em qualquer chat de IA."
}
```

- [ ] **Step 4: Create `js/config.js`**

```js
export const GITHUB_OWNER = 'Muzgeist';
export const GITHUB_REPO = 'Biblioteca-de-hikima';
export const SKILLS_FOLDER = 'skills';
export const SKILL_FILE_NAME = 'SKILL.md';
```

- [ ] **Step 5: Create `README.md`**

```markdown
# Biblioteca de Hikima

Uma vitrine pessoal de "skills" para IA: pacotes autocontidos com um
tutorial (`SKILL.md`) e as ferramentas prontas (scripts) que uma IA
qualquer pode usar, sem precisar reescrever nada do zero a cada
conversa nova.

🔗 **Site:** https://muzgeist.github.io/Biblioteca-de-hikima/

## Como funciona

Cada pasta dentro de `skills/` é uma skill independente:

```
skills/
  <nome-da-skill>/
    SKILL.md          # o que faz, quando usar, como usar, como funciona por dentro
    <arquivos de apoio, ex: scripts .py>
```

O site lê automaticamente a estrutura de `skills/` direto da API do
GitHub (sem build step) e mostra cada uma como um card com busca, filtro
por tag, visualização do tutorial e download individual ou em `.zip`.

## Como adicionar uma skill nova

1. Crie uma pasta nova dentro de `skills/` pelo próprio site do
   GitHub.com (botão "Add file" → "Upload files").
2. Inclua um `SKILL.md` seguindo o formato abaixo, junto com os
   arquivos de apoio que a skill precisar.
3. Pronto — na próxima visita, o site já lista a skill nova
   automaticamente. Nenhum passo de build é necessário.

### Formato do SKILL.md

```markdown
---
nome: Nome legível da skill
descricao: Uma frase explicando o que ela faz.
tags: [tag1, tag2]
arquivos: [arquivo1.py, arquivo2.py]
---

## O que essa skill faz
## Quando usar
## Informações que preciso pedir ao usuário
## Como usar as ferramentas
## Como funciona por dentro
```

## Estrutura do projeto

```
index.html
css/style.css
js/config.js       # constantes (owner, repo, nomes de pasta/arquivo)
js/skillParser.js  # parser do front-matter do SKILL.md
js/githubApi.js    # cliente genérico da API do GitHub
js/app.js          # liga tudo: busca, filtro, render, zip
skills/*/          # cada skill
```

## Desenvolvimento local

Sem build step. Para rodar os testes de lógica (parser de
front-matter e cliente da API do GitHub):

```bash
node --test js/
```

Para visualizar o site localmente:

```bash
python3 -m http.server 8000
# depois abra http://localhost:8000
```
```

- [ ] **Step 6: Commit and push**

```bash
git add .nojekyll .gitignore package.json README.md js/config.js
git commit -m "Scaffold project files and centralize config constants"
git push
```

---

### Task 2: SKILL.md front-matter parser

**Files:**
- Create: `js/skillParser.js`
- Test: `js/skillParser.test.js`

**Interfaces:**
- Produces: `parseSkillMarkdown(text: string) -> { frontmatter: object, body: string }`, used by `js/app.js` in Task 5.

- [ ] **Step 1: Write the failing tests**

Create `js/skillParser.test.js`:

```js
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
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `node --test js/skillParser.test.js`
Expected: FAIL — `skillParser.js` does not exist yet (module not found).

- [ ] **Step 3: Write the implementation**

Create `js/skillParser.js`:

```js
export function parseSkillMarkdown(text) {
  const match = text.match(/^---\n([\s\S]*?)\n---\n?([\s\S]*)$/);
  if (!match) {
    return { frontmatter: {}, body: text };
  }
  const [, rawFrontmatter, body] = match;
  const frontmatter = {};
  for (const line of rawFrontmatter.split('\n')) {
    const colonIndex = line.indexOf(':');
    if (colonIndex === -1) continue;
    const key = line.slice(0, colonIndex).trim();
    let value = line.slice(colonIndex + 1).trim();
    if (value.startsWith('[') && value.endsWith(']')) {
      value = value
        .slice(1, -1)
        .split(',')
        .map((item) => item.trim())
        .filter((item) => item.length > 0);
    }
    frontmatter[key] = value;
  }
  return { frontmatter, body: body.trim() };
}
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `node --test js/skillParser.test.js`
Expected: PASS (3 tests).

- [ ] **Step 5: Commit and push**

```bash
git add js/skillParser.js js/skillParser.test.js
git commit -m "Add SKILL.md front-matter parser"
git push
```

---

### Task 3: GitHub API client (generic — no owner/repo/folder hardcoded inside it)

**Files:**
- Create: `js/githubApi.js`
- Test: `js/githubApi.test.js`

**Interfaces:**
- Consumes: nothing from earlier tasks (deliberately generic/standalone).
- Produces:
  - `class RateLimitError extends Error`
  - `listSkillFolders(owner: string, repo: string, skillsFolder: string, fetchImpl = fetch) -> Promise<string[]>`
  - `fetchSkillFiles(owner: string, repo: string, skillsFolder: string, slug: string, fetchImpl = fetch) -> Promise<Array<{name: string, type: string, download_url: string}>>`
  - `fetchTextFile(downloadUrl: string, fetchImpl = fetch) -> Promise<string>`
  - `fetchBinaryFile(downloadUrl: string, fetchImpl = fetch) -> Promise<ArrayBuffer>`
  All consumed by `js/app.js` in Task 5 and Task 6, always called with the constants from `js/config.js` (never with literal strings inline in `app.js`).

- [ ] **Step 1: Write the failing tests**

Create `js/githubApi.test.js`:

```js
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
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `node --test js/githubApi.test.js`
Expected: FAIL — `githubApi.js` does not exist yet.

- [ ] **Step 3: Write the implementation**

Create `js/githubApi.js`:

```js
const API_BASE = 'https://api.github.com';

export class RateLimitError extends Error {
  constructor() {
    super('GitHub API rate limit exceeded');
    this.name = 'RateLimitError';
  }
}

async function githubGet(path, fetchImpl) {
  const response = await fetchImpl(`${API_BASE}${path}`, {
    headers: { Accept: 'application/vnd.github+json' },
  });
  if (response.status === 403 && response.headers.get('x-ratelimit-remaining') === '0') {
    throw new RateLimitError();
  }
  if (!response.ok) {
    throw new Error(`GitHub API error ${response.status} for ${path}`);
  }
  return response.json();
}

export async function listSkillFolders(owner, repo, skillsFolder, fetchImpl = fetch) {
  const items = await githubGet(`/repos/${owner}/${repo}/contents/${skillsFolder}`, fetchImpl);
  return items.filter((item) => item.type === 'dir').map((item) => item.name);
}

export async function fetchSkillFiles(owner, repo, skillsFolder, slug, fetchImpl = fetch) {
  return githubGet(`/repos/${owner}/${repo}/contents/${skillsFolder}/${slug}`, fetchImpl);
}

export async function fetchTextFile(downloadUrl, fetchImpl = fetch) {
  const response = await fetchImpl(downloadUrl);
  if (!response.ok) {
    throw new Error(`Failed to fetch ${downloadUrl}: ${response.status}`);
  }
  return response.text();
}

export async function fetchBinaryFile(downloadUrl, fetchImpl = fetch) {
  const response = await fetchImpl(downloadUrl);
  if (!response.ok) {
    throw new Error(`Failed to fetch ${downloadUrl}: ${response.status}`);
  }
  return response.arrayBuffer();
}
```

- [ ] **Step 4: Run the tests to verify they pass**

Run: `node --test js/githubApi.test.js`
Expected: PASS (5 tests).

- [ ] **Step 5: Commit and push**

```bash
git add js/githubApi.js js/githubApi.test.js
git commit -m "Add generic GitHub API client for discovering skills"
git push
```

---

### Task 4: Migrate the Moodle/AVA downloader as the first skill

**Files:**
- Create: `skills/moodle-ava-downloader/SKILL.md`
- Create: `skills/moodle-ava-downloader/moodle_common.py`
- Create: `skills/moodle-ava-downloader/moodle_scan.py`
- Create: `skills/moodle-ava-downloader/moodle_download.py`

**Interfaces:**
- Produces: the first real `skills/<slug>/` folder, which Task 5 and Task 6's manual verification steps rely on as live content to render against.

- [ ] **Step 1: Create `moodle_common.py`** (generalizes the hard-coded `ava.mg.senac.br` base URL into an environment variable; the rest of the logic is unchanged from the version already validated against a real Moodle instance)

```python
"""Funções compartilhadas entre moodle_scan.py e moodle_download.py."""
import http.cookiejar
import os
import re
import time
import requests
from bs4 import BeautifulSoup

BASE = os.environ.get("MOODLE_BASE_URL", "").rstrip("/")
if not BASE:
    raise SystemExit(
        "Defina a variável de ambiente MOODLE_BASE_URL antes de rodar "
        "(ex: export MOODLE_BASE_URL=https://ava.suainstituicao.br/edu)"
    )
COOKIE_FILE = os.environ.get("MOODLE_COOKIE_FILE", "moodle_cookies.txt")

RESOURCE_RE = re.compile(r"/mod/(resource|folder|assign|url|page)/view\.php\?id=(\d+)")

# rótulos de tipo que o Moodle gruda sem espaço no fim do nome do item na listagem
TRAILING_BADGE_RE = re.compile(r"(Arquivo|Pasta|Tarefa|URL|P[aá]gina)$")

INVALID_CHARS_RE = re.compile(r'[\\/:*?"<>|\r\n\t]')


def sanitize_name(name, max_len=150):
    name = INVALID_CHARS_RE.sub("-", name).strip(" .")
    name = re.sub(r"\s+", " ", name)
    return name[:max_len] if name else "sem-nome"


def make_session():
    jar = http.cookiejar.MozillaCookieJar(COOKIE_FILE)
    jar.load(ignore_discard=True, ignore_expires=True)
    for c in jar:
        if c.expires == 0:
            # cookies de sessão exportados com "0" são lidos como já expirados; corrige aqui
            c.expires = None
    s = requests.Session()
    s.cookies = jar
    s.headers.update({"User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0"})
    return s


def get_sesskey(html):
    m = re.search(r'"sesskey":"([^"]+)"', html)
    return m.group(1) if m else None


def get_courses(s):
    r = s.get(f"{BASE}/my/", timeout=30)
    r.raise_for_status()
    if "login/index.php" in r.url:
        return None
    sesskey = get_sesskey(r.text)
    if not sesskey:
        return None
    url = f"{BASE}/lib/ajax/service.php?sesskey={sesskey}&info=core_course_get_enrolled_courses_by_timeline_classification"
    payload = [{
        "index": 0,
        "methodname": "core_course_get_enrolled_courses_by_timeline_classification",
        "args": {"offset": 0, "limit": 0, "classification": "all", "sort": "fullname", "customfieldvalue": ""},
    }]
    r = s.post(url, json=payload, timeout=30)
    r.raise_for_status()
    data = r.json()
    if data[0].get("error"):
        return None
    return [(c["id"], c["fullname"]) for c in data[0]["data"]["courses"]]


def get_sections(s, course_id):
    r = s.get(f"{BASE}/course/view.php?id={course_id}", timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    sections = []
    for el in soup.select("li[data-sectionid]"):
        num = el.get("data-number")
        if num is None:
            continue
        title_el = (
            el.select_one('[id^="sectionid-"][id$="-title"]')
            or el.select_one(".sectionname")
            or el.select_one("a[title]")
        )
        if title_el and title_el.get_text(strip=True):
            name = title_el.get_text(strip=True)
        elif title_el and title_el.has_attr("title"):
            name = title_el["title"]
        else:
            name = f"Secao {num}"
        sections.append((int(num), name))
    sections.sort(key=lambda x: x[0])
    return sections


def get_section_items(s, course_id, section_num):
    r = s.get(f"{BASE}/course/view.php?id={course_id}&section={section_num}", timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    items = []
    seen = set()
    for a in soup.find_all("a", href=True):
        m = RESOURCE_RE.search(a["href"])
        if not m:
            continue
        kind, mid = m.group(1), m.group(2)
        key = (kind, mid)
        if key in seen:
            continue
        seen.add(key)
        name_tag = a.find(class_=re.compile("instancename|activityname"))
        name = name_tag.get_text(strip=True) if name_tag else a.get_text(strip=True)
        name = re.sub(r"\s+", " ", name).strip()
        name = TRAILING_BADGE_RE.sub("", name).strip()
        if not name:
            continue
        items.append((kind, mid, name, a["href"]))
    return items


def polite_sleep():
    time.sleep(0.25)
```

- [ ] **Step 2: Create `moodle_scan.py`**

```python
#!/usr/bin/env python3
"""Lista disciplinas e materiais disponíveis num Moodle, sem baixar nada.

Requer a variável de ambiente MOODLE_BASE_URL e um arquivo de cookies
de sessão (MOODLE_COOKIE_FILE, padrão "moodle_cookies.txt") — veja o
SKILL.md desta pasta para o passo a passo completo.
"""
import sys
from moodle_common import make_session, get_courses, get_sections, get_section_items, COOKIE_FILE


def main():
    try:
        s = make_session()
    except Exception as e:
        print(f"Erro lendo {COOKIE_FILE}: {e}")
        sys.exit(1)

    courses = get_courses(s)
    if courses is None:
        print("Sessão inválida/expirada (cookie vencido). Exporte os cookies de novo.")
        sys.exit(1)
    if not courses:
        print("Nenhuma disciplina encontrada.")
        sys.exit(1)

    print(f"Cursos/ambientes encontrados: {len(courses)}\n")
    total = 0
    for cid, cname in courses:
        print(f"##### CURSO: {cname} (id={cid}) #####")
        sections = get_sections(s, cid)
        if not sections:
            print("  (sem seções detectadas)\n")
            continue
        seen_global = set()
        for num, sname in sections:
            print(f"  === Seção {num}: {sname} ===")
            try:
                items = get_section_items(s, cid, num)
            except Exception as e:
                print(f"    [erro: {e}]")
                continue
            new_items = [it for it in items if (it[0], it[1]) not in seen_global]
            for it in items:
                seen_global.add((it[0], it[1]))
            if not new_items:
                print("    (nenhum item novo)" if items else "    (nenhum item)")
            for kind, mid, name, href in new_items:
                print(f"    [{kind}] {name}  ->  {href}")
                total += 1
        print()
    print(f"Total de itens únicos encontrados: {total}")


if __name__ == "__main__":
    main()
```

- [ ] **Step 3: Create `moodle_download.py`**

```python
#!/usr/bin/env python3
"""Baixa os materiais e atividades disponibilizados num Moodle,
organizados em pastas por disciplina."""
import os
import re
import sys
import urllib.parse
from email.message import Message

from bs4 import BeautifulSoup

from moodle_common import (
    make_session, get_courses, get_sections, get_section_items,
    sanitize_name, polite_sleep, COOKIE_FILE, BASE,
)

DEST_ROOT = "."


def parse_content_disposition_filename(header_value):
    if not header_value:
        return None
    msg = Message()
    msg["Content-Disposition"] = header_value
    return msg.get_filename()


def filename_from_pluginfile_url(url):
    path = urllib.parse.urlparse(url).path
    last = path.rsplit("/", 1)[-1]
    return urllib.parse.unquote(last) or None


def save_response_to_file(resp, dest_dir, fallback_name):
    name = parse_content_disposition_filename(resp.headers.get("Content-Disposition"))
    if not name:
        name = filename_from_pluginfile_url(resp.url)
    if not name:
        name = fallback_name
    name = sanitize_name(name)
    dest_path = os.path.join(dest_dir, name)
    if os.path.exists(dest_path):
        return dest_path, "ja_existia"
    os.makedirs(dest_dir, exist_ok=True)
    with open(dest_path, "wb") as f:
        for chunk in resp.iter_content(8192):
            f.write(chunk)
    return dest_path, "baixado"


def download_resource(s, href, dest_dir, fallback_name):
    r = s.get(href, timeout=60, stream=True)
    r.raise_for_status()
    ctype = r.headers.get("Content-Type", "")
    if ctype.startswith("text/html"):
        # não redirecionou direto pro arquivo; tenta achar o link real na página
        r.close()
        r2 = s.get(href, timeout=60)
        soup = BeautifulSoup(r2.text, "html.parser")
        main = soup.select_one("[role='main']") or soup
        link = main.select_one("a[href*='pluginfile.php'], iframe[src*='pluginfile.php'], object[data*='pluginfile.php']")
        if not link:
            return None, "sem_arquivo_identificado"
        real_url = link.get("href") or link.get("src") or link.get("data")
        r = s.get(real_url, timeout=60, stream=True)
        r.raise_for_status()
    path, status = save_response_to_file(r, dest_dir, fallback_name)
    r.close()
    return path, status


def download_folder(s, href, dest_dir):
    r = s.get(href, timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    results = []
    for a in soup.select("div.filemanager a[href*='pluginfile.php']"):
        file_url = a["href"]
        name = a.get_text(strip=True) or filename_from_pluginfile_url(file_url)
        fr = s.get(file_url, timeout=60, stream=True)
        fr.raise_for_status()
        path, status = save_response_to_file(fr, dest_dir, name)
        fr.close()
        results.append((name, status))
        polite_sleep()
    return results


def download_assign(s, href, dest_dir):
    r = s.get(href, timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")

    intro = soup.select_one(".activity-description, [data-region='activity-description']")
    intro_text = intro.get_text("\n", strip=True) if intro else ""

    due = ""
    for row in soup.select("table.generaltable tr"):
        cells = row.find_all("td")
        if len(cells) == 2 and ("Vencimento" in cells[0].get_text() or "Abertura" in cells[0].get_text()):
            due += f"{cells[0].get_text(strip=True)}: {cells[1].get_text(strip=True)}\n"

    os.makedirs(dest_dir, exist_ok=True)
    md_path = os.path.join(dest_dir, "enunciado.md")
    if not os.path.exists(md_path):
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(f"# Enunciado\n\n{due}\n\n{intro_text}\n")

    results = []
    for a in soup.select("a[href*='pluginfile.php']"):
        file_url = a["href"]
        # pega só anexos de instrução do professor; ignora entregas e feedback do aluno
        if "/mod_assign/introattachment/" not in file_url and "/mod_assign/intro/" not in file_url:
            continue
        name = a.get_text(strip=True) or filename_from_pluginfile_url(file_url)
        fr = s.get(file_url, timeout=60, stream=True)
        fr.raise_for_status()
        path, status = save_response_to_file(fr, dest_dir, name)
        fr.close()
        results.append((name, status))
        polite_sleep()
    return results


def resolve_url_resource(s, href):
    r = s.get(href, timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")
    main = soup.select_one("[role='main']") or soup
    for a in main.select("a[href]"):
        link = a["href"]
        if link.startswith("http") and BASE.split("//")[-1].split("/")[0] not in link:
            return link
    return None


def append_link(dest_dir, name, url):
    os.makedirs(dest_dir, exist_ok=True)
    path = os.path.join(dest_dir, "links.txt")
    line = f"{name} -> {url}\n"
    existing = ""
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            existing = f.read()
    if line not in existing:
        with open(path, "a", encoding="utf-8") as f:
            f.write(line)


def main():
    try:
        s = make_session()
    except Exception as e:
        print(f"Erro lendo {COOKIE_FILE}: {e}")
        sys.exit(1)

    courses = get_courses(s)
    if not courses:
        print("Sessão inválida/expirada, ou nenhuma disciplina encontrada. Exporte os cookies de novo.")
        sys.exit(1)

    ok, failed = 0, 0

    for cid, cname in courses:
        course_dir = os.path.join(DEST_ROOT, sanitize_name(cname))
        sections = get_sections(s, cid)
        print(f"\n=== {cname} ===")
        seen_global = set()
        for num, sname in sections:
            section_dir = os.path.join(course_dir, sanitize_name(sname))
            try:
                items = get_section_items(s, cid, num)
            except Exception as e:
                print(f"  [{sname}] erro ao listar: {e}")
                continue
            items = [it for it in items if (it[0], it[1]) not in seen_global]
            for it in items:
                seen_global.add((it[0], it[1]))
            if not items:
                continue
            print(f"  -- {sname} ({len(items)} itens) --")
            for kind, mid, name, href in items:
                try:
                    if kind == "resource":
                        path, status = download_resource(s, href, section_dir, name)
                        print(f"    [arquivo] {name}: {status}")
                    elif kind == "folder":
                        results = download_folder(s, href, os.path.join(section_dir, sanitize_name(name)))
                        if results:
                            print(f"    [pasta] {name}: {len(results)} arquivo(s)")
                        else:
                            print(f"    [pasta] {name}: vazia")
                    elif kind == "assign":
                        results = download_assign(s, href, os.path.join(section_dir, "Atividades", sanitize_name(name)))
                        print(f"    [tarefa] {name}: enunciado salvo, {len(results)} anexo(s)")
                    elif kind == "url":
                        real_url = resolve_url_resource(s, href)
                        if real_url:
                            append_link(section_dir, name, real_url)
                            print(f"    [link] {name}: salvo em links.txt")
                        else:
                            print(f"    [link] {name}: não consegui resolver a URL")
                    ok += 1
                except Exception as e:
                    print(f"    [ERRO] {name}: {e}")
                    failed += 1
                polite_sleep()

    print(f"\nConcluído. {ok} itens processados, {failed} com erro.")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Sanity-check the scripts import without errors**

```bash
cd skills/moodle-ava-downloader
MOODLE_BASE_URL=https://example.invalid/edu python3 -c "import moodle_common; import moodle_scan; import moodle_download; print('ok')"
```

Expected: `ok` printed, no `ImportError`/`SyntaxError`.

- [ ] **Step 5: Create `SKILL.md`**

```markdown
---
nome: Download de conteúdo de AVA/Moodle
descricao: Baixa PDFs/DOCs/slides e enunciados de atividades disponibilizados pelos professores num Moodle, organizados por disciplina.
tags: [moodle, educação, automação, scraping, python]
arquivos: [moodle_common.py, moodle_scan.py, moodle_download.py]
---

## O que essa skill faz

Baixa automaticamente, de um Ambiente Virtual de Aprendizagem baseado
em Moodle, todo o material que os professores disponibilizaram:
slides, PDFs, apostilas, e os enunciados/anexos de instrução das
atividades (tarefas). Organiza tudo em pastas por disciplina. NÃO
baixa nem envia as entregas do próprio aluno — só o que o professor
forneceu.

## Quando usar

Quando o usuário pedir para baixar/organizar o conteúdo de uma
disciplina ou curso inteiro de um Moodle (AVA de faculdade, escola,
curso técnico, etc.) para estudar offline, em vez de abrir e salvar
item por item manualmente.

## Informações que preciso pedir ao usuário

1. **A URL base do Moodle** (ex: `https://ava.suainstituicao.com.br/edu`).
   Como descobrir: peça para o usuário abrir qualquer página de uma
   disciplina no Moodle e olhar a URL — geralmente tem a forma
   `https://<algo>/course/view.php?id=123`; a URL base é tudo antes de
   `/course/...`.

2. **Um arquivo de cookies da sessão logada**, no formato Netscape
   (`cookies.txt`). Passo a passo para o usuário:
   - Instalar uma extensão de navegador tipo "Get cookies.txt LOCALLY"
     (Chrome Web Store — funciona em Chrome, Edge, Brave, Vivaldi).
   - Estar logado no Moodle no navegador.
   - Clicar na extensão e exportar os cookies **apenas do domínio do
     Moodle** (não "todos os cookies do navegador" — ver aviso abaixo).
   - Salvar o arquivo na mesma pasta onde os scripts vão rodar.

   **Aviso de segurança importante:** algumas dessas extensões, por
   padrão, exportam os cookies de TODOS os sites abertos/logados no
   navegador, não só do site atual. Isso vaza sessões ativas de outras
   contas (e-mail, bancos, redes sociais) num único arquivo de texto.
   Sempre confira o conteúdo do arquivo exportado antes de usar: ele
   deve conter só linhas do domínio do Moodle. Se vier cheio de outros
   domínios, filtre antes (ex: `grep` pelo domínio do Moodle) e apague
   com segurança (`shred -u` no Linux/Mac) o arquivo original com todos
   os cookies.

## Como usar as ferramentas

```bash
export MOODLE_BASE_URL="https://ava.suainstituicao.com.br/edu"
export MOODLE_COOKIE_FILE="moodle_cookies.txt"   # opcional, esse é o padrão

# 1. Primeiro, só listar o que existe (não baixa nada) — confirme com o usuário
python3 moodle_scan.py

# 2. Depois, baixar de verdade
python3 moodle_download.py
```

O download organiza os arquivos assim, a partir da pasta onde o
script roda:

```
<Nome do curso/ambiente>/
  <Nome da disciplina>/
    arquivo1.pdf
    arquivo2.pptx
    Atividades/
      <Nome da tarefa>/
        enunciado.md
        anexo1.docx
    links.txt   (links externos que não são arquivos para baixar)
```

Itens já baixados não são baixados de novo — pode rodar de novo com
segurança pra pegar só o que é novo.

## Como funciona por dentro (para manutenção)

- **Autenticação**: usa o cookie de sessão do Moodle diretamente, sem
  logar programaticamente (o Moodle costuma usar SSO via
  Microsoft/Google, difícil de automatizar do zero).
- **Pegadinha do `expires=0`**: cookies de sessão exportados no
  formato Netscape usam `0` pra dizer "expira quando o navegador
  fechar". A biblioteca `http.cookiejar` do Python, por padrão, lê
  `expires=0` como "expirou em 1970" e descarta o cookie. `make_session()`
  corrige isso trocando `expires=0` por `None` logo após carregar o
  arquivo.
- **Listagem de cursos**: a página `/my/` (painel) do Moodle 4.x
  carrega a lista de cursos via JavaScript/AJAX — não dá pra raspar o
  HTML direto. A solução é chamar o endpoint interno
  `lib/ajax/service.php` com o método
  `core_course_get_enrolled_courses_by_timeline_classification`,
  passando o `sesskey` extraído do HTML autenticado via regex
  `"sesskey":"([^"]+)"`.
- **Seções = disciplinas**: um único "curso" Moodle pode conter várias
  seções, e cada seção costuma ser uma disciplina de verdade (comum em
  faculdades que agrupam o semestre inteiro num só curso Moodle). A
  página de cada seção é `course/view.php?id=<curso>&section=<N>`; o
  nome da seção é extraído com fallback em cadeia
  (`#sectionid-*-title`, `.sectionname`, `a[title]`), porque temas e
  formatos diferentes do Moodle renderizam isso de jeitos diferentes.
- **Tipos de recurso tratados**: `mod_resource` (arquivo direto —
  geralmente redireciona 303 pro arquivo real em `pluginfile.php`),
  `mod_folder` (lista de arquivos dentro de `div.filemanager`),
  `mod_assign` (tarefas — baixa só anexos em
  `/mod_assign/introattachment/` ou `/mod_assign/intro/`, que são os
  anexos que o PROFESSOR colocou nas instruções; ignora de propósito
  `/mod_assign/assignsubmission_file/` e `/mod_assign/feedback_files/`,
  que são a entrega do próprio aluno e o feedback do professor na
  entrega), `mod_url` (resolve o link externo real dentro de
  `[role='main']` e só grava num `links.txt`, sem tentar baixar o
  destino).
- **Nomes de item com lixo colado**: a listagem de atividades no
  Moodle gruda o rótulo do tipo sem espaço no final do nome exibido
  (ex: "TDE 1Tarefa"). `TRAILING_BADGE_RE` remove esses sufixos
  conhecidos (`Arquivo`, `Pasta`, `Tarefa`, `URL`, `Página`).
```

- [ ] **Step 6: Commit and push**

```bash
git add skills/moodle-ava-downloader/
git commit -m "Add Moodle/AVA downloader as the first skill"
git push
```

---

### Task 5: Build the site UI — "ink, parchment, iron and blood" identity, search, tag filters, detail view

**Files:**
- Create: `index.html`
- Create: `css/style.css`
- Create: `js/app.js`

**Interfaces:**
- Consumes: `GITHUB_OWNER`, `GITHUB_REPO`, `SKILLS_FOLDER`, `SKILL_FILE_NAME` from `js/config.js` (Task 1); `parseSkillMarkdown` from `js/skillParser.js` (Task 2); `listSkillFolders`, `fetchSkillFiles`, `fetchTextFile`, `RateLimitError` from `js/githubApi.js` (Task 3).
- Produces: an `activeSkill` concept and the `#detail-overlay`/`#detail-download-zip` DOM elements that Task 6 wires a click handler onto.

**Copy reference (keep these exact strings — thematic where it's safe, literal where clarity matters):**

| Where | Text |
|---|---|
| `<title>` | Biblioteca de Hikima |
| H1 | Biblioteca de Hikima |
| Subtitle | O arquivo de Hikima — registros e ferramentas à espera de quem precisar. |
| Search placeholder | Buscar nos registros... |
| No results | Nenhum registro responde a essa busca. |
| Rate limit | Os registros estão temporariamente inacessíveis — o limite de consultas da API do GitHub foi atingido. Tente de novo em alguns minutos. |
| Generic load error | Não foi possível carregar os registros agora. |
| Zip button | Baixar tudo (.zip) |

- [ ] **Step 1: Create `index.html`**

```html
<!doctype html>
<html lang="pt-br">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>Biblioteca de Hikima</title>
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=IM+Fell+English:ital@0;1&family=Work+Sans:wght@400;500;600&display=swap" rel="stylesheet" />
<link rel="stylesheet" href="css/style.css" />
<script src="https://cdnjs.cloudflare.com/ajax/libs/marked/12.0.2/marked.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/jszip/3.10.1/jszip.min.js"></script>
</head>
<body>
<header class="page-header">
  <h1>Biblioteca de Hikima</h1>
  <p class="subtitle">O arquivo de Hikima — registros e ferramentas à espera de quem precisar.</p>
  <div class="search-row">
    <input id="search-input" type="search" placeholder="Buscar nos registros..." />
  </div>
  <div id="tag-filter-row" class="tag-filter-row"></div>
</header>

<main>
  <p id="status-message" class="status-message" hidden></p>
  <div id="skill-grid" class="skill-grid"></div>
</main>

<div id="detail-overlay" class="detail-overlay" hidden>
  <div class="detail-panel">
    <button id="detail-close" class="detail-close" aria-label="Fechar">×</button>
    <h2 id="detail-title"></h2>
    <div id="detail-body" class="detail-body"></div>
    <h3>Arquivos</h3>
    <ul id="detail-files"></ul>
  </div>
</div>

<script type="module" src="js/app.js"></script>
</body>
</html>
```

- [ ] **Step 2: Create `css/style.css`**

```css
:root {
  --ink: #171310;
  --ink-soft: #2a2016;
  --parchment: #e8daB2;
  --parchment-edge: #b9a772;
  --iron: #585b5e;
  --iron-soft: #9a9d9f;
  --brass: #9c7a3c;
  --blood: #7a1f1f;
  --blood-bright: #b33030;
  --bone: #efe1c6;
}

* { box-sizing: border-box; }

body {
  margin: 0;
  padding: 32px 16px 64px;
  background: var(--ink);
  color: var(--bone);
  font-family: "Work Sans", -apple-system, BlinkMacSystemFont, sans-serif;
}

.page-header {
  max-width: 900px;
  margin: 0 auto 40px;
  text-align: center;
}

.page-header h1 {
  font-family: "IM Fell English", Georgia, serif;
  font-size: 2.6rem;
  font-weight: 400;
  letter-spacing: 0.02em;
  margin: 0 0 10px;
  border-bottom: 2px solid var(--blood);
  display: inline-block;
  padding-bottom: 8px;
}

.subtitle {
  font-family: "IM Fell English", Georgia, serif;
  font-style: italic;
  color: var(--iron-soft);
  font-size: 1.05rem;
  margin: 0 0 24px;
}

.search-row {
  display: flex;
  justify-content: center;
}

#search-input {
  width: 100%;
  max-width: 440px;
  padding: 10px 16px;
  border-radius: 2px;
  border: 1px solid var(--iron);
  background: var(--parchment);
  color: var(--ink-soft);
  font-family: "Work Sans", sans-serif;
  font-size: 1rem;
}

#search-input:focus {
  outline: none;
  border-color: var(--blood-bright);
  box-shadow: 0 0 0 1px var(--blood-bright);
}

.tag-filter-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: center;
  margin-top: 14px;
}

.tag-chip {
  font-family: "Work Sans", sans-serif;
  font-size: 0.8rem;
  padding: 4px 12px;
  border-radius: 999px;
  border: 1px solid var(--iron);
  background: transparent;
  color: var(--iron-soft);
  cursor: pointer;
}

.tag-chip.active {
  border-color: var(--blood-bright);
  color: var(--bone);
  background: rgba(179, 48, 48, 0.15);
}

main {
  max-width: 1100px;
  margin: 0 auto;
}

.status-message {
  max-width: 640px;
  margin: 0 auto 24px;
  padding: 14px 18px;
  border: 1px solid var(--blood);
  border-radius: 2px;
  background: var(--ink-soft);
  color: var(--bone);
  text-align: center;
  font-size: 0.95rem;
}

.skill-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 20px;
}

.skill-card {
  position: relative;
  background: var(--parchment);
  color: var(--ink-soft);
  border-left: 1px solid var(--iron);
  border-right: 1px solid var(--iron);
  border-bottom: 1px solid var(--iron);
  border-top: 3px solid var(--blood);
  border-radius: 2px;
  padding: 20px;
  cursor: pointer;
}

.skill-card::before {
  content: '';
  position: absolute;
  top: 8px;
  left: 8px;
  width: 14px;
  height: 14px;
  border-top: 2px solid var(--brass);
  border-left: 2px solid var(--brass);
}

.skill-card:hover {
  border-top-color: var(--blood-bright);
}

.skill-card h3 {
  font-family: "IM Fell English", Georgia, serif;
  font-size: 1.25rem;
  font-weight: 400;
  margin: 6px 0 10px;
}

.skill-card p {
  margin: 0 0 14px;
  color: var(--ink-soft);
  font-size: 0.92rem;
  line-height: 1.5;
}

.tag-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.tag {
  font-size: 0.72rem;
  padding: 2px 10px;
  border-radius: 999px;
  border: 1px solid var(--parchment-edge);
  color: var(--ink-soft);
}

.detail-overlay {
  position: fixed;
  inset: 0;
  background: rgba(23, 19, 16, 0.85);
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding: 40px 16px;
  overflow-y: auto;
}

.detail-panel {
  position: relative;
  background: var(--parchment);
  color: var(--ink-soft);
  max-width: 700px;
  width: 100%;
  border-radius: 2px;
  border-top: 3px solid var(--blood);
  padding: 36px;
}

.detail-panel h2 {
  font-family: "IM Fell English", Georgia, serif;
  font-weight: 400;
  font-size: 1.8rem;
  margin: 0 0 18px;
}

.detail-close {
  position: absolute;
  top: 14px;
  right: 18px;
  background: none;
  border: none;
  font-size: 1.6rem;
  color: var(--iron);
  cursor: pointer;
}

.detail-body {
  line-height: 1.65;
}

.detail-body pre {
  background: var(--ink);
  color: var(--bone);
  padding: 14px;
  border-radius: 2px;
  overflow-x: auto;
  font-family: "Courier New", monospace;
}

#detail-files {
  padding-left: 20px;
}

#detail-files a {
  color: var(--blood);
}

.download-zip-btn {
  margin-top: 18px;
  padding: 10px 20px;
  border: 1px solid var(--blood-bright);
  border-radius: 2px;
  background: var(--blood-bright);
  color: var(--bone);
  font-family: "Work Sans", sans-serif;
  font-size: 1rem;
  cursor: pointer;
}

.download-zip-btn:hover {
  background: var(--blood);
}

@media (max-width: 480px) {
  .page-header h1 { font-size: 2rem; }
}
```

- [ ] **Step 3: Create `js/app.js`** (listing, search, tag filtering, and detail view — the zip button is wired in Task 6)

```js
import { GITHUB_OWNER, GITHUB_REPO, SKILLS_FOLDER, SKILL_FILE_NAME } from './config.js';
import { listSkillFolders, fetchSkillFiles, fetchTextFile, RateLimitError } from './githubApi.js';
import { parseSkillMarkdown } from './skillParser.js';

const grid = document.getElementById('skill-grid');
const statusMessage = document.getElementById('status-message');
const searchInput = document.getElementById('search-input');
const tagFilterRow = document.getElementById('tag-filter-row');
const overlay = document.getElementById('detail-overlay');
const detailTitle = document.getElementById('detail-title');
const detailBody = document.getElementById('detail-body');
const detailFiles = document.getElementById('detail-files');
const detailClose = document.getElementById('detail-close');

let allSkills = [];
let activeSkill = null;
const activeTags = new Set();

function showStatus(message) {
  statusMessage.textContent = message;
  statusMessage.hidden = false;
}

async function loadSkill(slug) {
  const files = await fetchSkillFiles(GITHUB_OWNER, GITHUB_REPO, SKILLS_FOLDER, slug);
  const skillMdFile = files.find((f) => f.name === SKILL_FILE_NAME);
  if (!skillMdFile) return null;
  const text = await fetchTextFile(skillMdFile.download_url);
  const { frontmatter, body } = parseSkillMarkdown(text);
  const declaredFiles = Array.isArray(frontmatter.arquivos) ? frontmatter.arquivos : [];
  const supportFiles = files.filter((f) => declaredFiles.includes(f.name));
  return {
    slug,
    nome: frontmatter.nome || slug,
    descricao: frontmatter.descricao || 'Sem descrição.',
    tags: Array.isArray(frontmatter.tags) ? frontmatter.tags : [],
    body,
    files: supportFiles,
  };
}

async function loadAllSkills() {
  let slugs;
  try {
    slugs = await listSkillFolders(GITHUB_OWNER, GITHUB_REPO, SKILLS_FOLDER);
  } catch (err) {
    if (err instanceof RateLimitError) {
      showStatus('Os registros estão temporariamente inacessíveis — o limite de consultas da API do GitHub foi atingido. Tente de novo em alguns minutos.');
    } else {
      showStatus('Não foi possível carregar os registros agora.');
    }
    return [];
  }

  const results = await Promise.allSettled(slugs.map(loadSkill));
  const skills = [];
  results.forEach((result, index) => {
    if (result.status === 'fulfilled' && result.value) {
      skills.push(result.value);
    } else if (result.status === 'rejected') {
      console.warn(`Falha ao carregar a skill "${slugs[index]}":`, result.reason);
    }
  });
  return skills;
}

function renderTagFilters(skills) {
  const allTags = new Set();
  for (const skill of skills) {
    for (const tag of skill.tags) allTags.add(tag);
  }
  tagFilterRow.innerHTML = '';
  for (const tag of [...allTags].sort()) {
    const chip = document.createElement('button');
    chip.type = 'button';
    chip.className = 'tag-chip';
    chip.textContent = tag;
    chip.addEventListener('click', () => {
      if (activeTags.has(tag)) {
        activeTags.delete(tag);
        chip.classList.remove('active');
      } else {
        activeTags.add(tag);
        chip.classList.add('active');
      }
      applyFilters();
    });
    tagFilterRow.appendChild(chip);
  }
}

function applyFilters() {
  const query = searchInput.value.trim().toLowerCase();
  const filtered = allSkills.filter((skill) => {
    const haystack = [skill.nome, skill.descricao, ...skill.tags].join(' ').toLowerCase();
    const matchesText = haystack.includes(query);
    const matchesTags = activeTags.size === 0 || skill.tags.some((t) => activeTags.has(t));
    return matchesText && matchesTags;
  });
  renderSkills(filtered);
}

function renderSkills(skills) {
  grid.innerHTML = '';
  if (skills.length === 0 && allSkills.length > 0) {
    const empty = document.createElement('p');
    empty.className = 'status-message';
    empty.textContent = 'Nenhum registro responde a essa busca.';
    grid.appendChild(empty);
    return;
  }
  for (const skill of skills) {
    const card = document.createElement('div');
    card.className = 'skill-card';
    card.innerHTML = `
      <h3>${skill.nome}</h3>
      <p>${skill.descricao}</p>
      <div class="tag-list">${skill.tags.map((t) => `<span class="tag">${t}</span>`).join('')}</div>
    `;
    card.addEventListener('click', () => openDetail(skill));
    grid.appendChild(card);
  }
}

function openDetail(skill) {
  activeSkill = skill;
  detailTitle.textContent = skill.nome;
  detailBody.innerHTML = marked.parse(skill.body);
  detailFiles.innerHTML = skill.files
    .map((f) => `<li><a href="${f.download_url}" target="_blank" rel="noopener">${f.name}</a></li>`)
    .join('');
  overlay.hidden = false;
}

function closeDetail() {
  overlay.hidden = true;
  activeSkill = null;
}

searchInput.addEventListener('input', applyFilters);

detailClose.addEventListener('click', closeDetail);
overlay.addEventListener('click', (event) => {
  if (event.target === overlay) closeDetail();
});

loadAllSkills().then((skills) => {
  allSkills = skills;
  renderTagFilters(skills);
  renderSkills(allSkills);
});

export { activeSkill, openDetail, closeDetail };
```

- [ ] **Step 4: Commit and push**

```bash
git add index.html css/style.css js/app.js
git commit -m "Build skill listing, search, tag filters, and detail view with the Hikima identity"
git push
```

- [ ] **Step 5: Manual verification (requires the human partner)**

Wait about a minute for GitHub Pages to rebuild, then ask the user to open https://muzgeist.github.io/Biblioteca-de-hikima/ and confirm:
- The page renders in the dark ink/parchment identity (not a generic white page) with the "IM Fell English" title font visibly loaded.
- The "Download de conteúdo de AVA/Moodle" card appears as a parchment tile with its description and tags.
- Tag chips appear above the grid (one per unique tag across loaded skills) and clicking one filters the grid; clicking it again un-filters.
- Typing in the search box filters the same way; typing something that matches nothing shows "Nenhum registro responde a essa busca."
- Clicking the card opens the detail view with the rendered tutorial text and lists `moodle_common.py`, `moodle_scan.py`, `moodle_download.py` as files with working download links.

---

### Task 6: Add the "download everything as .zip" feature

**Files:**
- Modify: `index.html` (add the zip button inside `.detail-panel`)
- Modify: `js/app.js` (import `fetchBinaryFile`, add the zip-building function, wire the button)

**Interfaces:**
- Consumes: `fetchSkillFiles`, `fetchBinaryFile` from `js/githubApi.js` (Task 3); `GITHUB_OWNER`, `GITHUB_REPO`, `SKILLS_FOLDER`, `SKILL_FILE_NAME` from `js/config.js`; `activeSkill` state and `#detail-overlay` from Task 5's `js/app.js`.

- [ ] **Step 1: Modify `index.html`**

Add this line right after the `</ul>` that closes `#detail-files` (still inside `.detail-panel`):

```html
    <button id="detail-download-zip" class="download-zip-btn">Baixar tudo (.zip)</button>
```

- [ ] **Step 2: Modify `js/app.js`'s import line**

Change:

```js
import { listSkillFolders, fetchSkillFiles, fetchTextFile, RateLimitError } from './githubApi.js';
```

to:

```js
import { listSkillFolders, fetchSkillFiles, fetchTextFile, fetchBinaryFile, RateLimitError } from './githubApi.js';
```

- [ ] **Step 3: Add the DOM reference and the zip function to `js/app.js`**

Add near the other `document.getElementById` calls:

```js
const detailDownloadZip = document.getElementById('detail-download-zip');
```

Add this function (anywhere after `closeDetail` is defined):

```js
async function downloadActiveSkillZip() {
  if (!activeSkill) return;
  const zip = new JSZip();
  const files = await fetchSkillFiles(GITHUB_OWNER, GITHUB_REPO, SKILLS_FOLDER, activeSkill.slug);
  const skillMdFile = files.find((f) => f.name === SKILL_FILE_NAME);
  const filesToZip = skillMdFile ? [skillMdFile, ...activeSkill.files] : activeSkill.files;
  await Promise.all(
    filesToZip.map(async (file) => {
      const buffer = await fetchBinaryFile(file.download_url);
      zip.file(file.name, buffer);
    }),
  );
  const blob = await zip.generateAsync({ type: 'blob' });
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = `${activeSkill.slug}.zip`;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}
```

And wire the click handler next to the other `addEventListener` calls:

```js
detailDownloadZip.addEventListener('click', downloadActiveSkillZip);
```

- [ ] **Step 4: Commit and push**

```bash
git add index.html js/app.js
git commit -m "Add client-side .zip download per skill"
git push
```

- [ ] **Step 5: Manual verification (requires the human partner)**

Ask the user to open the live site, click the Moodle skill card, click "Baixar tudo (.zip)", then confirm the downloaded `moodle-ava-downloader.zip` contains exactly 4 files (`SKILL.md`, `moodle_common.py`, `moodle_scan.py`, `moodle_download.py`) and that each opens without corruption.

---

### Task 7: Final end-to-end verification

**Files:** none (verification only).

- [ ] **Step 1: Automated structural check of the deployed site**

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://muzgeist.github.io/Biblioteca-de-hikima/
curl -s https://muzgeist.github.io/Biblioteca-de-hikima/ | grep -o 'id="skill-grid"'
```

Expected: `200` on the first line, `id="skill-grid"` printed on the second.

- [ ] **Step 2: Ask the user to confirm the full experience in their own browser**

Ask them to open https://muzgeist.github.io/Biblioteca-de-hikima/ fresh (hard refresh) and confirm, as a final sign-off:
- The page loads with no visible error banner, in the ink/parchment identity.
- The Moodle skill card is there, search and tag filters work, detail view renders, and the `.zip` download works.
- This confirms v1 is live and working end-to-end — no further action needed unless they spot something wrong.
