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
