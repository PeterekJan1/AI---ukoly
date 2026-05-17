# claude-code-setup

Nastavení kódovacího agenta Claude Code pro full-stack TypeScript projekt — todo aplikaci / blog platformu.

Tento repozitář slouží jako šablona konfigurace Claude Code CLI včetně MCP serverů, subagentů a skillů.

---

## Co to je

Claude Code je Anthropic CLI nástroj, který umožňuje AI asistentovi pracovat přímo v terminálu, číst soubory,
spouštět příkazy a automatizovat vývojové úkoly. Tato konfigurace ho nastavuje pro konkrétní projekt a workflow.

Součásti konfigurace:

| Soubor / Složka | Účel |
|---|---|
| `CLAUDE.md` | Hlavní instrukce pro agenta — konvence projektu, pravidla, zakázané akce |
| `.claude/settings.json` | Povolené nástroje, hooks, oprávnění shellu |
| `.mcp.json` | MCP servery (filesystem, github, fetch) |
| `.claude/agents/` | Specializovaní subagenti (frontend, backend, tester) |
| `.claude/commands/` | Skilly — příkazy spustitelné přes `/název` |

---

## Požadavky

- [Claude Code CLI](https://claude.ai/code) — nainstalovaný a přihlášený (`claude login`)
- Node.js 18+
- Git

---

## Jak to použít

### 1. Naklonuj repozitář

```bash
git clone https://github.com/<tvůj-username>/claude-code-setup.git
cd claude-code-setup
```

### 2. Zkopíruj `.claude/` do svého projektu

```bash
cp -r .claude/ ~/muj-projekt/.claude/
cp CLAUDE.md ~/muj-projekt/CLAUDE.md
```

### 3. Nastav MCP servery

Uprav cesty v `.claude/.mcp.json` — `filesystem.args` musí ukazovat na kořen tvého projektu:

```json
"args": ["/absolutní/cesta/k/projektu/src"]
```

Pro GitHub MCP server nastav token:

```bash
export GITHUB_TOKEN=ghp_...
```

### 4. Spusť Claude Code

```bash
cd ~/muj-projekt
claude
```

---

## MCP Servery

| Server | Co dělá | Klíčová schopnost |
|---|---|---|
| `filesystem` | Čte a zapisuje soubory přes MCP protokol | Prochází `./src`, čte komponenty a routes bez nutnosti Bash |
| `github` | Práce s GitHub API — PR, issues, commits | Načte diff PR, přidá review komentář, vytvoří issue |
| `fetch` | Stahuje webové stránky a dokumentaci | Přečte Next.js docs, npm README, MDN referenci |

---

## Subagenti

Subagenti jsou specializované AI instance spouštěné z hlavního agenta přes `Agent` tool. Každý zná konvence
své domény a dostane zúžený kontext — nevytváří šum pro úkoly mimo jeho oblast.

| Agent | Soubor | Specializace |
|---|---|---|
| Frontend | `.claude/agents/frontend.md` | React komponenty, Tailwind, TypeScript props |
| Backend | `.claude/agents/backend.md` | API routes, error handling, validace |
| Tester | `.claude/agents/tester.md` | Vitest / Jest, integrační testy, edge cases |

---

## Skilly (Commands)

Skilly jsou příkazy spustitelné přes `/název-příkazu` přímo v Claude Code REPL. Každý skill je Markdown soubor
v `.claude/commands/` s instrukcemi co udělat a jak.

| Skill | Příkaz | Co udělá |
|---|---|---|
| Generuj komponentu | `/generate-component Button` | Vytvoří `src/components/Button/index.tsx` + README |
| Napiš API endpoint | `/write-api-endpoint POST /api/posts` | Vytvoří route handler + typy v `src/types/api/` |
| PR review | `/pr-review 42` | Načte diff PR #42 přes GitHub MCP a vypíše strukturovaný review |

---

## Příklady použití

```
# Vygeneruj novou React komponentu
/generate-component TodoItem

# Napiš nový API endpoint
/write-api-endpoint GET /api/todos

# Udělej PR review
/pr-review 15
```

---

## Struktura projektu (cílová aplikace)

Tato konfigurace předpokládá Next.js 15 projekt s touto strukturou:

```
src/
├── app/
│   ├── api/          ← API routes (backend agent)
│   └── (pages)/      ← Next.js stránky
├── components/       ← React komponenty (frontend agent)
├── types/
│   └── api/          ← Request/Response typy
└── __tests__/        ← Testy (test agent)
```

---

## Jak přidat nový skill

1. Vytvoř soubor `.claude/commands/nazev-skillu.md`
2. Napiš instrukce — co skill dostane jako vstup (`$ARGUMENTS`), co má udělat, jaký výstup vyprodukovat
3. Příkaz je okamžitě dostupný jako `/nazev-skillu` v Claude Code

## Jak přidat nového agenta

1. Vytvoř soubor `.claude/agents/nazev.md`
2. Napiš systémový prompt — doménu, VZDY/NIKDY pravidla, kontext projektu
3. Hlavní agent ho může spustit přes `Agent` tool s odkazem na tento soubor
