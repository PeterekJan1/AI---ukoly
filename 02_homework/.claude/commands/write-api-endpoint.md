# Skill: Napiš API endpoint

Spouštěj jako: `/write-api-endpoint <METODA> <cesta> [volitelný popis]`

Příklady:
```
/write-api-endpoint GET /api/todos
/write-api-endpoint POST /api/todos vytvoření nového úkolu s validací
/write-api-endpoint DELETE /api/todos/:id smazání úkolu podle ID
/write-api-endpoint GET /api/posts stránkovaný seznam blog příspěvků
```

---

## Co tento skill udělá

1. Přečte `$ARGUMENTS` — první slovo je HTTP metoda, druhé je cesta, zbytek je popis
2. Spustí backend agenta (`.claude/agents/backend.md`) s úkolem vytvořit endpoint
3. Vytvoří nebo aktualizuje `src/app/api/<endpoint>/route.ts`
4. Vytvoří nebo aktualizuje `src/types/api/<endpoint>-api.ts` s Request + Response typy
5. Spustí `npm run typecheck` — při chybách opraví

---

## Výstupní soubory

### `src/types/api/<endpoint>-api.ts`

Povinné pořadí v souboru:
1. `<Name>ApiRequest` interface (pro POST/PUT/PATCH)
2. `<Name>ApiResponse` interface — popisuje pouze `T`, ne `{ success, data }` wrapper
3. Pomocné typy (pokud jsou potřeba)

### `src/app/api/<endpoint>/route.ts`

Povinná struktura:
- Import `handleError`, potřebné Error třídy z `@/utils/errorHandler`
- Import `log` z `@/lib/serverLogger`
- Zod schema pro validaci vstupu (POST/PUT/PATCH)
- Handler funkce obalená v `try/catch → handleError`
- `withCache` wrapper pro GET export

---

## Pravidla pro generování

- Cesta `/api/todos/:id` → soubor `src/app/api/todos/[id]/route.ts`
- VZDY zkontroluj `src/types/api/` — pokud soubor existuje, přidej typy bez mazání stávajících
- GET endpoint VZDY dostane `withCache` — výjimka jen pokud popis explicitně říká "bez cache"
- POST/PUT/PATCH VZDY obsahuje Zod validaci před jakoukoliv logikou
- SQL dotazy musí být parameterized — `$1, $2`, ne string interpolace

---

## Mapování metoda → akce

| Metoda | Typická akce | Cache | Validace vstupu |
|---|---|---|---|
| GET | Čtení dat, seznam nebo detail | Ano | Ne (jen query params) |
| POST | Vytvoření záznamu | Ne | Ano (Zod body schema) |
| PUT | Celková aktualizace | Ne | Ano (Zod body schema) |
| PATCH | Částečná aktualizace | Ne | Ano (Zod partial schema) |
| DELETE | Smazání | Ne | ID z URL params |

---

## Výstup do konzole

Po vygenerování vypiš:

```
✅ Route handler:  src/app/api/<endpoint>/route.ts
✅ Typy:           src/types/api/<endpoint>-api.ts

Endpoint:
  <METODA> /api/<endpoint>
  Request:  <Name>ApiRequest
  Response: <Name>ApiResponse

Použití na frontendu:
  const { data } = useApi<[Name]ApiResponse>('/api/<endpoint>');
```
