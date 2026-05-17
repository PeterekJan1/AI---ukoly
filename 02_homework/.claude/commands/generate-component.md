# Skill: Generuj React komponentu

Spouštěj jako: `/generate-component <NázevKomponenty> [volitelný popis]`

Příklady:
```
/generate-component TodoItem
/generate-component SearchBar s debounce vstupem a clear tlačítkem
/generate-component PostCard pro zobrazení náhledu blog příspěvku
```

---

## Co tento skill udělá

1. Přečte `$ARGUMENTS` — první slovo je název komponenty (PascalCase), zbytek je volitelný popis
2. Zkontroluje `src/components/` — pokud komponenta existuje, upozorní a nepřepíše
3. Spustí frontend agenta (`.claude/agents/frontend.md`) s úkolem vytvořit komponentu
4. Vytvoří `src/components/<NázevKomponenty>/index.tsx`
5. Vytvoří `src/components/<NázevKomponenty>/README.md`
6. Spustí `npm run typecheck` — pokud TypeScript hlásí chyby, opraví je

---

## Výstupní soubory

### `src/components/<Name>/index.tsx`

Musí obsahovat:
- `interface <Name>Props` těsně nad komponentou
- `export default function <Name>({ ...props }: <Name>Props)`
- Tailwind třídy pro light + dark mode
- Žádné inline styles, žádný `any`

### `src/components/<Name>/README.md`

Musí obsahovat:
- Krátký popis (1–2 věty) k čemu komponenta slouží
- Tabulku props (název, typ, povinný, popis)
- Příklad použití (kopírovatelný snippet)
- Odkaz na relevantní typy v `src/types/` pokud existují

---

## Pravidla pro generování

- Název komponenty VŽDY PascalCase — pokud uživatel napsal `todo-item`, přepiš na `TodoItem`
- Pokud popis obsahuje zmínku o datech z API, komponenta je dostane jako props — nefetchuje sama
- Pokud komponenta zobrazuje seznam, přidej prázdný stav (`empty state`)
- Pokud popis zmiňuje loading, přidej skeleton nebo spinner prop
- Pokud komponenta přijímá callback (`onToggle`, `onClick`, `onSubmit`), VŽDY ho typuj explicitně

---

## Výstup do konzole

Po vygenerování vypiš:

```
✅ Komponenta vytvořena: src/components/<Name>/index.tsx
✅ README:              src/components/<Name>/README.md

Použití:
  import <Name> from '@/components/<Name>';
  <Name> prop1="..." />
```
