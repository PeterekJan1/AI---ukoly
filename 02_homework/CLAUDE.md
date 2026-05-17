# Full-stack Todo / Blog App

Next.js 15 + TypeScript + Tailwind CSS + PostgreSQL aplikace. Tato konfigurace nastavuje Claude Code agenta
pro vývoj a údržbu projektu.

Konvence pro agenty jsou v [.claude/agents/](./.claude/agents/) a skilly v [.claude/commands/](./.claude/commands/).

## Stack

- **Frontend**: Next.js 15 (App Router), React 18, TypeScript, Tailwind CSS
- **Backend**: Next.js API Routes, Zod validace
- **Databáze**: PostgreSQL (přímé SQL dotazy, bez ORM)
- **Testy**: Vitest + Testing Library
- **CI**: GitHub Actions

## Pravidla

- [.claude/agents/frontend.md](./.claude/agents/frontend.md) — React komponenty, Tailwind, props typy
- [.claude/agents/backend.md](./.claude/agents/backend.md) — API routes, error handling, validace
- [.claude/agents/tester.md](./.claude/agents/tester.md) — Vitest/Jest, integrační testy

## Skilly

- [.claude/commands/generate-component.md](./.claude/commands/generate-component.md) — `/generate-component`
- [.claude/commands/write-api-endpoint.md](./.claude/commands/write-api-endpoint.md) — `/write-api-endpoint`
- [.claude/commands/pr-review.md](./.claude/commands/pr-review.md) — `/pr-review`

## Konvence — přehled

### Typy

- Všechny typy v `src/types/` — NIKDY nedefinuj typy inline v komponentách
- API typy v `src/types/api/[endpoint]-api.ts`, formát: `[Name]ApiRequest` / `[Name]ApiResponse`
- NIKDY nepoužívej `any` — použij `unknown` + type guard nebo konkrétní interface

### Komponenty

- Každá komponenta v `src/components/[Name]/index.tsx`
- Props interface VZDY nad komponentou ve stejném souboru
- VZDY Tailwind CSS — žádné inline styles ani vlastní CSS soubory pro layout

### API Routes

- Každý endpoint vrací `{ success: true, data: T }` nebo `{ success: false, error: string }`
- GET endpointy VZDY s cache wrapprem
- VZDY `try/catch` s centrálním `handleError` — žádný ruční `NextResponse.json({error: ...})`

### Git

- Branch naming: `feat/`, `fix/`, `chore/` prefix
- Commit zprávy v angličtině, imperativ (`Add`, `Fix`, `Remove`)
- PR VŽDY popisuje proč, ne co (to je vidět z diffu)

### SQL

- Vždy PostgreSQL syntaxe
- NIKDY string concatenation v dotazech — parameterized queries s `$1, $2, ...`
- BIGINT z DB konvertuj na `number` přes helper `convertBigIntToNumber`

## Co v konfiguraci není

- **Autentizace** — `AuthContext` je stub, bez NextAuth / Clerk / vlastního JWT
- **Sentry / monitoring** — logování přes `console` nebo vlastní logger, bez error trackingu
- **Redis / cache** — cache je in-memory, per-instance
- **Email / notifikace** — připraveno přes typy, bez SMTP integrace
- **Deployment config** — žádný Vercel / Docker config, to patří do projektu

## Jak přidat nový skill

1. Vytvoř `.claude/commands/nazev.md`
2. Použij `$ARGUMENTS` pro vstup z příkazové řádky
3. Příkaz dostupný jako `/nazev` okamžitě

## Jak přidat nového agenta

1. Vytvoř `.claude/agents/nazev.md`
2. Piš systémový prompt — kontext, VZDY/NIKDY pravidla, výstupní formát
3. Spouštěj z hlavního agenta přes `Agent` tool s `subagent_type: "nazev"`
