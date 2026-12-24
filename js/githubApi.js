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
