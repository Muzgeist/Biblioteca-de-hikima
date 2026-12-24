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
