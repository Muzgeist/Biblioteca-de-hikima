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
