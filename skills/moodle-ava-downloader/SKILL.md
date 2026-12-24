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
