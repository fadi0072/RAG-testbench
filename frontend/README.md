# Frontend (Next.js dashboard)

Not scaffolded yet. Create it with:

```bash
pnpm create next-app@latest . --ts --tailwind --app --eslint
pnpm dlx shadcn@latest init
```

Planned screens (one per feature in the design):

| Route | Screen | Backend call |
|---|---|---|
| `/` | Knowledge bases list + create | `POST /v1/knowledge-bases` |
| `/kb/[id]/documents` | PDF upload, web source, status table (polling) | `POST .../documents`, `POST .../web-sources`, `GET .../documents` |
| `/kb/[id]/settings` | Config form, version history | `PUT .../config` |
| `/kb/[id]/chat` | Chat with numbered citations; click opens the chunk | `POST /v1/query` |

Set `NEXT_PUBLIC_API_URL=http://localhost:8000`.
