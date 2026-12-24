import { GITHUB_OWNER, GITHUB_REPO, SKILLS_FOLDER, SKILL_FILE_NAME } from './config.js';
import { listSkillFolders, fetchSkillFiles, fetchTextFile, fetchBinaryFile, RateLimitError } from './githubApi.js';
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
const detailDownloadZip = document.getElementById('detail-download-zip');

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

searchInput.addEventListener('input', applyFilters);

detailDownloadZip.addEventListener('click', downloadActiveSkillZip);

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
