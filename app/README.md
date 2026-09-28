# IITM Practice app (PLAN phase A1)

Static practice engine: no backend, no accounts yet. Loads `public/data/*.json`, exported from `data/questions/`.

```bash
python scripts/export_app_data.py      # from the repo root: refresh public/data (publishable items only)
cd app && npm install
npm run dev                            # http://localhost:5173
npm test                               # grading + rendering checks over every exported item (vitest)
npm run build && npm run e2e           # phone-sized browser smoke tests on the built app (Playwright)
```

- Question kinds: mcq, msq, nat (tolerance, accepts 3/4 and 1,200), comprehension groups, sql (sql.js in the browser, result sets
  compared against the reference query on `public/sql/<schema>.sql`).
- Progress is per device (localStorage). Accounts and sync come in A2 (Supabase).
- The private Python bank never goes into `public/`. `--include-private --out app/.private-data` is for local use only
  (gitignored); the app will serve it behind login in A2.
