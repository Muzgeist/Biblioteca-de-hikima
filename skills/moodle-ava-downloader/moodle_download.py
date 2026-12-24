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
