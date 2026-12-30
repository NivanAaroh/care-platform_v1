# Deployment (not yet performed)
## Recommended first setup
One virtual machine in an Indian region with a persistent disk, running `node server.js` under systemd, behind an HTTPS reverse proxy such as Caddy. The server already serves the web page, so no separate frontend host (Vercel) is needed. Serverless hosts do not suit SQLite.

Run exactly one server process. Scheduled work reads its state from the database and runs from a timer inside that process, so it resumes after a restart.

Move to managed PostgreSQL (with pgvector), object storage and a separate worker when one server is no longer enough. That is a code change, not a setting.

## Environment
ADMIN_EMAIL, ADMIN_PASSWORD (first run); SECURE=1; APP_URL=https://your-host; HOST/PORT/DB
ANTHROPIC_API_KEY; AI_PRICES; AI_DAILY_LIMIT
EMBEDDINGS_URL, EMBEDDINGS_KEY, EMBEDDINGS_MODEL
RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET, RAZORPAY_WEBHOOK_SECRET
RESEND_API_KEY, EMAIL_FROM (address on a domain verified with the provider)
RATE_LIMIT (requests per minute per connecting address, default 600; behind a proxy all users share one address, so raise it and limit at the proxy)

## Backups
Daily: `node backup.js /backups/$(date +%F)`, then copy the folder off the machine, encrypted. Practise a restore (steps in backup.js).

## Also needed
Disk encryption, uptime and error monitoring, log retention, secret storage outside the code.
