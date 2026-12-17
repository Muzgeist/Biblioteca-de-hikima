# Biblioteca de Hikima — site de skills para IA

## Contexto e objetivo

O usuário usa IA em múltiplos lugares diferentes (chats diversos, não
amarrado a uma ferramenta específica) e costuma construir programas
próprios reutilizáveis (ex: um downloader de conteúdo de AVA/Moodle, um
motor de partículas para um jogo chamado "Panteão"). Hoje, cada vez que
uma dessas ferramentas é necessária numa conversa nova com uma IA, o
conhecimento de como ela funciona e os próprios arquivos precisam ser
recriados ou reexplicados do zero.

O objetivo é um site pessoal, publicado no GitHub Pages do próprio
usuário, que funcione como uma vitrine de "skills" — pacotes
autocontidos (tutorial + ferramentas prontas) que podem ser baixados em
poucos cliques e anexados à conversa de qualquer IA, em qualquer lugar.

Não há vínculo estrutural com o formato de skills do Claude Code — o
formato aqui é próprio, pensado para ser lido por qualquer IA que
aceite receber arquivos de contexto.

## Escopo

Incluído nesta primeira versão:
- Estrutura de pastas para organizar skills dentro do repositório.
- Um site estático (HTML/CSS/JS puro, sem framework) publicado via
  GitHub Pages.
- Descoberta automática das skills via API pública do GitHub (sem
  build step, sem backend).
- Busca/filtro simples por texto.
- Download de arquivos individuais e de um `.zip` por skill, ambos
  gerados no navegador.
- A primeira skill migrada para esse formato: o downloader de conteúdo
  do AVA Senac (Moodle), generalizado para qualquer instância Moodle.

Fora do escopo por ora (YAGNI — revisitar se a necessidade aparecer):
- Autenticação, upload pelo próprio site, ou qualquer escrita no
  repositório a partir da página.
- Categorização avançada (tags são só texto livre simples).
- Testes automatizados — é uma ferramenta pessoal de um usuário único;
  validação é manual, no navegador.
- Suporte a múltiplos autores/colaboradores.

## Estrutura do repositório

```
/
  .nojekyll            # impede o GitHub Pages de processar os arquivos
                        # com Jekyll (isso bagunçaria front-matter YAML
                        # e qualquer coisa parecida com {{ }}/{% %} nos
                        # SKILL.md e no código das ferramentas)
  index.html
  style.css
  app.js
  skills/
    <slug-da-skill>/
      SKILL.md
      <arquivos de apoio, ex: scripts .py>
```

Cada subpasta direta de `skills/` é uma skill. O nome da pasta é o
identificador único (slug). Não há arquivo de índice/manifesto manual
— adicionar uma skill nova é só criar a pasta (via upload no
GitHub.com, arrastando os arquivos) e o site passa a listá-la na
próxima visita, sem nenhum passo de build.

## Formato do SKILL.md

Front-matter YAML + corpo em markdown com seções fixas:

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
(o quê pedir, e como o usuário consegue obter cada informação)

## Como usar as ferramentas
(passo a passo de execução)

## Como funciona por dentro
(decisões não óbvias, armadilhas descobertas, o que saber para editar
sem redescobrir tudo do zero)
```

O campo `arquivos` no front-matter é a lista explícita dos arquivos de
apoio daquela skill (além do próprio SKILL.md) — usado pelo site para
saber o que incluir no `.zip` e o que listar como download individual,
sem precisar adivinhar a partir da listagem bruta de diretório.

## Arquitetura do site

Site 100% estático, sem servidor e sem build step. Toda a lógica roda
no navegador de quem visita.

**Descoberta das skills (app.js, ao carregar a página):**
1. `GET https://api.github.com/repos/<user>/<repo>/contents/skills`
   para listar as pastas existentes.
2. Para cada pasta, `GET .../contents/skills/<slug>/SKILL.md`, decodifica
   o base64 retornado, extrai o front-matter (nome, descrição, tags,
   arquivos) e o corpo markdown.
3. Monta um card por skill na grade principal com nome, descrição e
   tags.

**Busca:** campo de texto que filtra os cards já carregados em memória
por nome/descrição/tags — sem nova chamada de rede.

**Detalhe de uma skill:** ao clicar num card, renderiza o corpo do
`SKILL.md` (via `marked.js`, carregado por CDN) e lista os arquivos
declarados em `arquivos`, cada um com um link de download direto
(usando o campo `download_url` que a API do GitHub já devolve —
conteúdo bruto, sem limite de tamanho, ao contrário do campo `content`
em base64 da própria API que é limitado a ~1MB).

**Download em `.zip`:** botão que busca o conteúdo de cada arquivo da
skill (SKILL.md + os listados em `arquivos`) via `download_url`, monta
um `.zip` no navegador com `JSZip` (CDN) e dispara o download do
arquivo final — nada é enviado para nenhum servidor.

## Tratamento de erros

- **Rate limit da API do GitHub** (60 req/hora sem autenticação):
  se uma resposta vier com status 403 e `X-RateLimit-Remaining: 0`,
  mostra um aviso amigável na página ("limite de acesso à API do
  GitHub atingido, tente novamente em alguns minutos") em vez de
  quebrar silenciosamente. Para uso pessoal isso não deve ocorrer na
  prática.
- **Skill sem SKILL.md:** pasta é ignorada na listagem (não quebra o
  carregamento das demais).
- **SKILL.md com front-matter inválido/incompleto:** usa o nome da
  pasta como fallback de nome, e mostra "sem descrição" no card.

## Validação

Sem suíte de testes automatizada — escopo e público (um usuário só)
não justificam o investimento agora. Validação manual cobrindo:
listagem carrega corretamente, busca filtra como esperado, download
individual funciona, `.zip` gerado contém exatamente os arquivos
declarados e abre sem corrupção, e o aviso de rate-limit aparece
corretamente quando simulado.

## Primeira skill: downloader de AVA/Moodle

A ferramenta construída nesta mesma conversa (`senac_common.py`,
`senac_download.py`, `senac_scan.py`) é migrada para
`skills/moodle-ava-downloader/`, generalizando o que hoje está
hard-coded para `ava.mg.senac.br`:
- URL base do Moodle via parâmetro/variável, não fixa no código.
- O `SKILL.md` documenta, entre outras coisas: por que os cookies
  precisam ser exportados *apenas do domínio do Moodle* (e o risco de
  exportar todos os cookies do navegador por engano), o bug do
  `expires=0` sendo lido como já expirado por `http.cookiejar`, o uso
  do endpoint AJAX interno do Moodle para listar cursos matriculados
  (`core_course_get_enrolled_courses_by_timeline_classification`), e a
  distinção entre anexos de instrução (`mod_assign/introattachment`) e
  entregas do próprio aluno (`assignsubmission_file`), que devem ser
  ignoradas no download.
