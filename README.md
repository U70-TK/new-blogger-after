# MicroBlogging (Twitter-like) - Monorepo

This workspace contains a microblogging app split into 4 containerized services:

- `micro_blog_api` - Backend (FastAPI)
- `micro_blog_frontend` - Frontend (React + Vite)
- `nginx` - Nginx proxy + static server
- `postgres` - Postgres image with init SQL

Run with:

```bash
docker-compose up --build
```

See `user-stories.md` for user stories and acceptance criteria.
# new-blogger-after
