# Auditoria da organização Git — qBittorrent 5.3.1 (Engenharia de Software III)

Auditoria feita em 08/12/2026, no repositório local do trabalho. Nenhum commit
foi criado, nenhum histórico foi alterado e nenhuma autoria foi atribuída. Todos
os números abaixo vêm de comandos Git executados no repositório e da API do
GitHub.

---

## 1. A tag `release-5.3.1` existe localmente?

**Não.** O repositório local não tem nenhuma tag:

```bash
$ git tag -l | wc -l
0

$ git rev-parse release-5.3.1
fatal: ambiguous argument 'release-5.3.1': unknown revision or path not in the working tree.
```

Consequência: **não é possível obter o hash da tag a partir do repositório
local**. Isso não é um erro de digitação; a cópia foi criada a partir de um
snapshot do código, com um único commit inicial, e não de um `git clone` do
repositório oficial com histórico e tags.

---

## 2. Hash exato do commit da tag

O hash foi obtido no repositório oficial
(`github.com/qbittorrent/qBittorrent`), na API de referências:

| Item | Valor |
| :--- | :--- |
| Tag | `release-5.3.1` (tag anotada) |
| Hash do objeto de tag | `a9c7d3a041c82b86d54e11a80f9ad481a1d8756d` |
| Hash do **commit** apontado | `f3cfbccd42dc07e7aa174b525f6d6dfd2d0595a0` |
| Autor da tag | `sledgehammer999 <hammered999@gmail.com>` |
| Data da tag | 24/11/2026, 01:26:39 UTC |
| Assinatura PGP | verificada (`verified: true`, motivo `valid`) |
| Mensagem | `5.3.1 release` |

Uma tag anotada tem **dois** hashes: o da tag (o objeto que guarda mensagem e
assinatura) e o do commit que ela aponta. Ao citar no relatório, o correto é:
"tag `release-5.3.1` → commit `f3cfbccd42dc07e7aa174b525f6d6dfd2d0595a0`".

---

## 3. Hash da tag × commits citados nos relatórios

| Commit | Hash | O que é | Onde é citado |
| :--- | :--- | :--- | :--- |
| Commit oficial da tag 5.3.1 | `f3cfbccd…` | commit real da versão 5.3.1 no repositório oficial | **não é citado** em nenhum documento atual |
| `fa3ffd5` | `fa3ffd5…` | "primeiro commit" da cópia local: snapshot do código 5.3.1 feito pela equipe em 02/12/2026 | `ETAPA2-PIRAMIDE-TESTES.md`, `ETAPA3-COBERTURA.md`, `ETAPA4-METRICAS.md`, `ETAPA6-TESTABILIDADE.md`, `ETAPA7-CONTRIBUICAO.md` |
| `36fbbd3` | `36fbbd3a202b1c5be4a99de1cd03b23be999679f` | HEAD atual da branch `testes/melhoria-cobertura` | documentos das Etapas 6/7 (estado de trabalho) |

**O que isso significa:** `fa3ffd5` **não é** o commit da tag 5.3.1. É um commit
local que contém o mesmo código-fonte (a versão foi confirmada em
`src/base/version.h.in`: `5.3.1`, build 0, status vazio). Dizer "release-5.3.1
(commit `fa3ffd5`)" mistura duas coisas diferentes: a versão do produto e o
commit da cópia de trabalho.

Formulação correta para o relatório:

> "Versão analisada: 5.3.1, confirmada em `src/base/version.h.in` e na tag
> oficial `release-5.3.1` (commit `f3cfbccd…`). Os trabalhos foram feitos sobre
> uma cópia local do código, registrada no commit `fa3ffd5`, sem o histórico
> original do projeto."

---

## 4. Arquivos de análise estão versionados?

| Conteúdo | Versionado? | Situação |
| :--- | :--- | :--- |
| Código-fonte do projeto (`src/`, `test/`, `dist/`, `.github/`) | **Sim** | 1.671 arquivos em `src`, 27 em `test` |
| Dados de cobertura (`cobertura/*.csv`, `por_arquivo.csv`, `por_diretorio.csv`) | **Sim** | CSV e HTML de cobertura rastreados |
| Métricas (`metricas/*.csv`) | **Sim** | 10 arquivos |
| Scripts e CSV de testes (`testes/*`) | **Sim** | 7 arquivos, incluindo `contar_assercoes.py` e `cobertura_por_funcao.py` |
| Relatórios `ETAPA*.md` | **Não** | 14 arquivos untracked |
| Patches `ETAPA6-REFATORACAO.patch` e `ETAPA7-NOVOS-TESTES.patch` | **Não** | untracked |
| Build instrumentado (`build-cov/`) | **Sim, indevidamente** | 954 arquivos rastreados |

Situação atual do `git status`:

```text
94  untracked (??)
16  modificados ( M)
```

Os 16 modificados são arquivos `.gcov` dentro de `build-cov/`, alterados pelas
execuções de teste. Isso mostra o problema: **artefatos de build estão dentro do
repositório** e mudam a cada execução.

O relatório de cobertura foi gerado antes disso: `cobertura/` tem 569 arquivos
rastreados, incluindo HTML de navegação e 27 relatórios do `gcovr`. O projeto
oficial não versiona `build/`, e o `.gitignore` local ignora `build/`, mas **não
ignora `build-cov/`**.

---

## 5. Arquivos ainda untracked

Total: **94 entradas**. Grupos:

1. **Relatórios e patches (16):**
   `ETAPA0-ESCOLHA-PROJETO.md`, `ETAPA1-EVIDENCIAS.md`,
   `ETAPA2-PIRAMIDE-TESTES.md`, `ETAPA2-COMPLEMENTO-PIRAMIDE.md`,
   `ETAPA3-COBERTURA.md`, `ETAPA3-COMPLEMENTO-COBERTURA.md`,
   `ETAPA4-METRICAS.md`, `ETAPA4-COMPLEMENTO-METRICAS.md`,
   `ETAPA5-TESTES-QUALITATIVOS.md`, `ETAPA5-COMPLEMENTO-TESTES.md`,
   `ETAPA6-TESTABILIDADE.md`, `ETAPA6-COMPLEMENTO-TESTABILIDADE.md`,
   `ETAPA7-CONTRIBUICAO.md`, `ETAPA7-COMPLEMENTO-CONTRIBUICAO.md`,
   `ETAPA6-REFATORACAO.patch`, `ETAPA7-NOVOS-TESTES.patch`.
2. **Artefatos de build (78):** `build-cov/Testing/` e arquivos `.gcov` gerados
   pelas execuções.

Nenhum relatório aparece no histórico: `git log --all -- 'ETAPA*'` não retorna
nada. Ou seja, **a documentação inteira existe só na pasta de trabalho** e se
perde se a máquina falhar ou se alguém fizer `git clean -fdx`.

---

## 6. Histórico de commits da equipe

```text
$ git shortlog -sne --all
    23  viiiioi500-cell <viiiioi500@gmail.com>
     1  dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>
```

| Autor | Commits | Observação |
| :--- | ---: | :--- |
| `viiiioi500-cell <viiiioi500@gmail.com>` | 23 | todos os commits locais; mensagens repetidas ("Commit Victhor", "victhor commit", "primeiro commit") |
| `dependabot[bot]` | 1 | commit `b608182`, em branch remota `origin/dependabot/...`; é automação do GitHub, não um integrante |
| Ezequias | **0** | nenhum commit |
| Cesar | **0** | nenhum commit |
| Luan | **0** | nenhum commit |

Total de commits na branch atual: **23**. O remoto `origin` é
`https://github.com/viiiioi500-cell/raioXcelv.git`, com `main` em `fa3ffd5`; a
branch `testes/melhoria-cobertura` está **22 commits à frente** e não foi
enviada.

Também não há como confirmar participação por outro caminho: não existem
commits assinados, nem `Co-authored-by`, nem branches com nome de integrante.

---

## 7. Quem tem commits próprios

Somente **Victhor** (conta `viiiioi500-cell`) tem commits no repositório. O
`dependabot` não é pessoa. Ezequias, Cesar e Luan **não têm autorias
registradas** no histórico atual.

Isso não prova que eles não participaram do trabalho; prova apenas que o
repositório não registra a contribuição deles. Para o relatório, é preciso
escolher entre registrar a contribuição de cada um (com commits próprios) ou
declarar que a autoria do repositório é de um integrante só.

---

## 8. Como organizar commits incrementais por integrante

Regras gerais, sem reescrever o histórico:

1. **Não reescrever o passado.** Não usar `git rebase -i`, `git commit --amend`
   em commits já enviados, nem `filter-branch`. Acrescentar commits novos.
2. **Uma branch por frente de trabalho.** Exemplo:
   `etapa3-cobertura`, `etapa4-metricas`, `etapa5-testes`, `etapa6-testabilidade`,
   `etapa7-testes-duration`. Cada pessoa trabalha na sua branch.
3. **Uma pessoa, uma identidade.** Cada integrante configura o próprio Git antes
   de commitar:
   ```bash
   git config user.name "Nome do integrante"
   git config user.email "email do integrante"
   ```
   Sem isso, todos os commits saem com o mesmo autor, como acontece hoje.
4. **Commits pequenos e temáticos.** Um commit por assunto, com mensagem no
   padrão do projeto (o repositório oficial usa `TIPO: Descrição`, por exemplo
   `BUGFIX: ...`, `WEBUI: ...`). Exemplos para este trabalho:
   - `DOCS: adiciona justificativa do projeto (Etapa 0)`
   - `DOCS: documenta a pirâmide de testes (Etapa 2)`
   - `TEST: adiciona scripts de cobertura (Etapa 3)`
   - `REFACTOR: injeta locale em friendlyUnitCompact (Etapa 6)`
   - `TEST: adiciona 21 casos para userFriendlyDuration (Etapa 7)`
5. **Separar código de documentação.** Um commit que muda `src/` ou `test/` e um
   commit que adiciona `ETAPA*.md`. Assim fica claro o que é contribuição de
   software e o que é entrega acadêmica.
6. **Não versionar build.** Antes de adicionar, remover o build do índice:
   ```bash
   git rm -r --cached build-cov
   printf '\n# build instrumentado do trabalho\nbuild-cov/\n' >> .gitignore
   ```
   Isso **não apaga** os arquivos do disco; só deixa de rastreá-los.
7. **Adicionar a documentação e os patches:**
   ```bash
   git add ETAPA*.md ETAPA6-REFATORACAO.patch ETAPA7-NOVOS-TESTES.patch
   git commit -m "DOCS: adiciona relatórios das etapas 0 a 7 e patches"
   ```
8. **Registrar a contribuição de quem ainda não commitou.** Cada integrante cria
   a própria branch, a partir do mesmo ponto, e faz commits com o próprio autor:
   ```bash
   git switch -c etapa4/cesar main       # exemplo
   ```
   Se a pessoa não puder usar o Git, o correto é declarar isso no relatório e
   **não** criar commits em nome dela.
9. **Marcar a entrega com tag.** Quando o trabalho estiver fechado:
   ```bash
   git tag -a entrega-final -m "Entrega de Engenharia de Software III"
   ```
10. **Enviar a branch, não só `main`:**
    ```bash
    git push -u origin testes/melhoria-cobertura
    ```

Nada disso foi executado. Os comandos estão aqui como orientação.

---

## 9. Checklist do que falta

| # | Item | Situação | Ação |
| ---: | :--- | :--- | :--- |
| 1 | Tag `release-5.3.1` disponível localmente | ✘ ausente | Documentar que a versão foi confirmada por `version.h.in` e pela tag oficial; ou buscar a tag do repositório oficial |
| 2 | Hash oficial do commit da versão | ✔ obtido (`f3cfbccd…`) | Citar no relatório como commit da tag |
| 3 | Separação entre versão do produto e commit local | ⚠ imprecisa | Trocar "release-5.3.1 (commit `fa3ffd5`)" pela formulação da seção 3 |
| 4 | Relatórios `ETAPA*.md` versionados | ✘ untracked (14) | `git add` + commit de documentação |
| 5 | Patches versionados | ✘ untracked (2) | idem |
| 6 | Dados de cobertura, métricas e scripts versionados | ✔ | — |
| 7 | Build fora do repositório | ✘ 954 arquivos rastreados | `git rm -r --cached build-cov` + `.gitignore` |
| 8 | Árvore de trabalho limpa | ✘ 94 untracked + 16 modificados | Commitar docs; parar de rastrear build |
| 9 | Commits por integrante | ✘ só 1 autor | Cada um configura identidade e commita na sua branch |
| 10 | Mensagens de commit descritivas | ✘ repetidas | Padronizar (`DOCS:`, `TEST:`, `REFACTOR:`) |
| 11 | Branch de trabalho enviada ao remoto | ✘ 22 commits à frente | `git push -u origin testes/melhoria-cobertura` |
| 12 | Remoto é o projeto oficial | ✘ é repositório pessoal | Se o professor exigir, criar fork do oficial ou explicar no relatório |
| 13 | Histórico do projeto oficial preservado | ✘ 1 commit | Explicar que a cópia é um snapshot, não um clone |
| 14 | Tag de entrega | ✘ não existe | Criar `entrega-final` ao fechar |
| 15 | Autoria declarada honestamente no relatório | pendente | Ver texto da seção 10 |

---

## 10. Texto pronto para o relatório

> **Organização do repositório.** O trabalho foi feito sobre uma cópia local do
> código do qBittorrent 5.3.1, registrada no commit `fa3ffd5`, criado em
> 02/12/2026. Essa cópia não é um clone do repositório oficial: ela não contém o
> histórico de desenvolvimento nem as tags do projeto. A versão analisada foi
> confirmada pelo arquivo `src/base/version.h.in`, que define a versão 5.3.1 com
> status de release estável, e pela tag oficial `release-5.3.1`, que aponta para
> o commit `f3cfbccd42dc07e7aa174b525f6d6dfd2d0595a0` no repositório
> `github.com/qbittorrent/qBittorrent`.
>
> O repositório de trabalho tem 23 commits, todos com autoria da conta
> `viiiioi500-cell`. Não há commits registrados em nome dos demais integrantes
> (Ezequias, Cesar e Luan) e não há histórico que permita atribuir contribuições
> individuais. Os 16 relatórios e patches produzidos pelas etapas estão na pasta
> de trabalho, mas ainda não foram versionados; os dados de cobertura, as
> métricas e os scripts de análise estão versionados.
>
> Também foi identificado que o diretório de build instrumentado (`build-cov/`)
> foi incluído no repositório, com 954 arquivos, e que 16 arquivos `.gcov` mudam
> a cada execução da suíte. Recomenda-se retirar o build do controle de versão e
> manter apenas código, scripts e resultados consolidados.
>
> Para tornar o repositório rastreável, o grupo deve: versionar a documentação e
> os patches em commits separados; padronizar mensagens no formato `TIPO:
> descrição`; fazer com que cada integrante configure a própria identidade no Git
> e registre as suas contribuições na própria branch; enviar a branch de trabalho
> ao remoto; e marcar a entrega com uma tag. Essas ações devem ser feitas por
> pessoas, com as próprias contas, sem reescrever o histórico existente.

---

## 11. Comandos usados na auditoria

```bash
git tag -l | wc -l                       # 0
git rev-parse release-5.3.1              # fatal: unknown revision
git rev-parse HEAD                       # 36fbbd3a202b1c5be4a99de1cd03b23be999679f
git branch -a                            # main, etapa6-testabilidade, testes/melhoria-cobertura
git remote -v                            # origin = github.com/viiiioi500-cell/raioXcelv.git
git log --pretty=format:'%h | %an | %ad | %s' --date=short
git shortlog -sne --all                  # 23 viiiioi500-cell; 1 dependabot
git status --porcelain | awk '{print $1}' | sort | uniq -c   # 94 ??, 16 M
git ls-files build-cov | wc -l           # 954
git log --all -- 'ETAPA*'                # vazio
git rev-list --left-right --count origin/main...HEAD         # 0 22
```

Consulta externa (API do GitHub), para a tag oficial:

```text
GET https://api.github.com/repos/qbittorrent/qBittorrent/git/ref/tags/release-5.3.1
GET https://api.github.com/repos/qbittorrent/qBittorrent/git/tags/a9c7d3a0…
```
