# Security Notes

Before pushing or deploying:

- Never commit `.env`.
- Copy `.env.example` to `.env` locally and fill in real values.
- Use a long random `JWT_SECRET_KEY`.
- URL-encode special characters in `DATABASE_URL` passwords, for example `@` becomes `%40`.
- Keep uploaded resumes and generated documents out of Git. They are ignored under `data/`.
- Disable demo users in public or production deployments with `ENABLE_DEMO_USER="false"`.
- Rotate API keys if they were ever shared in chat, screenshots, commits, or logs.
