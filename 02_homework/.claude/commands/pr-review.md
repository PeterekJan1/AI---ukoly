# Skill: PR Review

Spouštěj jako: `/pr-review <číslo PR>` nebo `/pr-review` (pro aktuální branch)

Příklady:
```
/pr-review 42
/pr-review 15
/pr-review          ← zkontroluje diff aktuální branch vs main
```

---

## Co tento skill udělá

1. Přečte `$ARGUMENTS` — číslo PR, nebo bez argumentu použije aktuální branch
2. Načte diff přes GitHub MCP server (`github` → `get_pull_request_diff`)
3. Zkontroluje změny podle checklist níže
4. Vypíše strukturovaný review komentář

---

## Checklist kontroly

### TypeScript a typy

- [ ] Žádný `any` typ — musí být `unknown` nebo konkrétní interface
- [ ] API Response typy v `src/types/api/` — ne inline v komponentě nebo handlerech
- [ ] Props interface existuje nad každou novou komponentou
- [ ] `useApi<T>` má generik — ne `useApi('/api/...')` bez typu

### API Routes

- [ ] Každý endpoint vrací `{ success: true, data }` nebo `{ success: false, error }`
- [ ] Každý handler obalený v `try/catch` s `return handleError(error)`
- [ ] POST/PUT/PATCH má Zod validaci vstupu
- [ ] GET endpoint má `withCache` wrapper (nebo vysvětlení proč ne)
- [ ] Žádné `console.log` — pouze `log.debug` / `log.error` ze serverLoggeru

### React komponenty

- [ ] Žádné inline styles (`style={{...}}`)
- [ ] Tailwind třídy mají dark mode variantu (`dark:`)
- [ ] Input a Select mají `text-gray-900 dark:text-white`
- [ ] Žádný `useEffect` pro data fetching

### Testy

- [ ] Nová funkce / endpoint má alespoň jeden test
- [ ] Testy pokrývají happy path i error stav
- [ ] Žádné `it.skip` bez komentáře

### Obecné

- [ ] Žádné `rm -rf`, `DROP TABLE`, `--force` push v commit historii
- [ ] Commit zprávy v imperativu (`Add`, `Fix`, `Remove`)
- [ ] Nové soubory na správném místě (typy v `src/types/`, komponenty v `src/components/`)

---

## Výstupní formát review

```markdown
## PR Review: #<číslo> — <název PR>

### Celkové hodnocení
✅ Schváleno / ⚠️ Schváleno s výhradami / ❌ Vyžaduje změny

---

### Nalezené problémy

#### ❌ Kritické (blokují merge)
- `src/app/api/todos/route.ts:23` — chybí `try/catch`, neodchycená chyba způsobí 500

#### ⚠️ Upozornění (doporučené opravit)
- `src/components/TodoItem/index.tsx:8` — input nemá `dark:text-white`, text bude na tmavém pozadí neviditelný

#### 💡 Návrhy (volitelné)
- `src/types/api/todos-api.ts` — `createdAt` jako `string` je OK, ale `Date` by zjednodušilo zpracování

---

### Co je dobře
- Správná struktura odpovědi `{ success, data }` na všech endpointech
- Zod validace vstupů u POST handlerů
- Testy pokrývají happy path i 400 error stav
```

---

## Kdy nepoužívat

- Na vlastní PR těsně před mergem — review od sebe sama má slepá místa, požádej kolegu
- Na PR s více než 50 soubory — rozděl PR na menší části, pak review dává smysl
