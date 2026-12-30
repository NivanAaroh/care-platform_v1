# Progress
## Completed
Login, password change, admin password reset; user editing, activation, roles and editable permissions; patients and records; notes and care plans; appointments (reschedule, cancel, no-show, local time display, 30 minute overlap check); care team; billing with manual payments and billing totals; care services; progress measures and trends; assistant lifecycle, reference text, assignment, chat, daily limit, token and cost tracking; analytics; settings; audit log; backup script; basic security headers.

## Pending
Self-service password reset by email; OpenAI/self-hosted providers (add to PROVIDERS in server.js, plus a per-agent provider field); payment gateway (not designed yet); editing care plans and service details in place; invoice editing and date filter; browser and mobile testing.

## Needs external infrastructure or professional review
HTTPS, encryption at rest, scheduled off-site backups, email/SMS, security testing, regulatory and clinical safety review.

## Known bugs and limits
- Account editor sets at most two roles; saving it drops a third.
- Appointments made before this version have no time zone.
- Analytics date ranges use UTC dates (schedule uses local dates).
- Login rate limit resets on restart.
- Audit log records changes and patient record views, not logins or list views.

## Settings (environment)
ANTHROPIC_API_KEY, AI_MODELS, AI_DAILY_LIMIT (default 50 messages per patient), AI_PRICES (JSON, USD per million tokens: {"model-id":[input,output]}), SECURE=1.

## Latest batch
Knowledge upload (PDF, DOCX, TXT, MD, CSV) with full-text search; five server-run agent tools; doctor approval of AI suggestions; care plan editing that keeps earlier versions; per-assistant usage.

## Still open from this batch
- Admin view of conversations is deliberately absent: admins have no clinical record access. Doctors see conversations.
- Search is keyword based, not semantic. Scanned PDFs have no OCR. PDF needs poppler-utils.
- Uploading or deleting documents does not return an assistant to draft.
- Tool record_progress trusts the model to copy the value the patient stated; doctors should check readings.
- Browser test does not cover creating assistants, uploading, chat, or buttons on populated screens. Next step: extend browser_test.py.
- Live Claude API (including tool use) never called: no key.

## Tests
`node test.js`: PASS (AI stubbed; includes retrieval, a tool call and approval). `python3 browser_test.py`: PASS (login, account creation, patient registration, each menu screen; phone width overflow check).

## Multi-tenant batch (latest; overrides older notes above)
Done: one database per organization (care.db is "main"; others in care.db.orgs/); platform operator (super admin of main) creates organizations, sets user and monthly AI-call limits, sees usage and estimated AI cost; optional semantic search with re-index; per-assistant reply length and history; 24 hour in-app appointment reminders; patient-message alerts; multi-organization backup; patients now land on My care.

Semantic search: set EMBEDDINGS_URL (full OpenAI-compatible embeddings endpoint), EMBEDDINGS_KEY, EMBEDDINGS_MODEL, then use Re-index (also after changing model). Without it, keyword search. Vectors are stored in SQLite and compared in memory (fine for small libraries, not pgvector scale). Patient messages and documents are sent to that provider.

Not done: organization subscription plans, organization invoices and AI charging, payment gateway, email/SMS integration, follow-up reminders separate from appointments, assistant version history and conversation settings, named shared knowledge bases, care team in browser test, organization suspension/deletion, rate limiting beyond login and patient chat.
Limits: organization ID is typed at sign-in; one process only; the same email can exist in several organizations.

Tests (all pass): node test.js; node search_test.js; python3 browser_test.py (journey with stub AI; patient at phone width). Live Claude and live embeddings never called.

## SaaS batch (latest; overrides older notes above)
Done: editable plans with monthly/annual prices and user, patient and AI limits; 14 day trial once; plan change, cancel, renewal invoices with extra AI call charges, block after 7 days overdue (new users and AI only; records stay readable); Razorpay orders, verification, webhook, refunds; published assistant versions with rollback; AI retry on 429/5xx; connection test; subscription data in the main database.

Rules to know: upgrades apply when paid (no proration); a refund does not change the subscription; an "AI call" is one model request (tool use and admin tests count); knowledge documents are not versioned; plan changes reach existing subscribers only when they next pay.

Environment: ANTHROPIC_API_KEY; EMBEDDINGS_URL, EMBEDDINGS_KEY, EMBEDDINGS_MODEL; RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET, RAZORPAY_WEBHOOK_SECRET; SECURE=1 behind HTTPS. Webhook URL: https://your-host/api/webhooks/razorpay (events payment.captured, order.paid, payment.failed, refund.processed).

Tests (all pass, providers simulated): node test.js; node search_test.js; node saas_test.js; python3 browser_test.py.
Not tested: any live provider (Claude, embeddings, Razorpay sandbox); renewal/overdue job; full restore onto a running server; payment window, plan editing, refund and version buttons in a browser.

Pending: email, SMS, password reset email, follow-up reminders, delivery tracking; pgvector (vectors persist in SQLite, ranking happens in memory); object storage, job queue, central logging and monitoring, deployment config; agent access rules per role and conversation settings; GST tax invoices; proration.

Open security risks: no encryption at rest; no MFA; rate limits only on login and patient chat, held in memory; inline scripts allowed by content policy; audit log can be altered by anyone with server access; no independent penetration test or regulatory review.

## Communications and security batch (latest)
Done: persistent email queue with retries (Resend adapter), generic notification emails, payment receipt and renewal emails, delivery log and opt-out; emailed password reset; authenticator-app sign in with admin reset; request rate limit; patient AI consent (existing patients must agree before chatting; care team can read chats); patient data download; DEPLOY.md.

Tests (all pass, providers simulated): test.js, search_test.js, saas_test.js, ops_test.js, browser_test.py (platform admin, organization admin, doctor, care team, patient).
Live tests: none; no credentials were configured. "accepted" email status is not proof of delivery.

Pending: SMS (India needs DLT registration and approved templates); delivery webhooks; email verification; editable templates; follow-up reminders; payment status polling, AI usage aggregation and scheduled reports; data retention rules; DPDP and ABDM work; monitoring; managed database, object storage and separate worker.
Security gaps: two-step sign in is optional and its secrets are stored unencrypted; no recovery codes; no encryption at rest; rate limit is per address and in memory; inline scripts allowed; no independent security review.
