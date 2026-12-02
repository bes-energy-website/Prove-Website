# PROVE Commissioning — provecx.ca

Website for PROVE Commissioning. Static HTML/CSS pages served by Cloudflare, with a Python Worker that stores customer requests from the contact form in a Cloudflare D1 database.

## Structure

| Path | What it is |
|---|---|
| `pages/` | Page content (the `<main>` of each page). Edit these. |
| `build.py` | Python script that wraps each page with the shared header, footer and meta tags and writes the finished HTML to `public/`. Also writes `sitemap.xml` and `robots.txt`. |
| `public/` | The finished site that Cloudflare serves: HTML, `css/site.css`, `js/`, `img/`. |
| `src/entry.py` | Python Worker. Handles `/api/*` only; every other URL is served straight from `public/`. |
| `migrations/` | D1 database schema (the `enquiries` table). |
| `wrangler.jsonc` | Cloudflare configuration: Worker, static assets, D1 binding, custom domains. |

## Pages

| URL | File |
|---|---|
| `/` | `pages/index.html` |
| `/commissioning` | `pages/commissioning.html` |
| `/approach` | `pages/approach.html` |
| `/about` | `pages/about.html` |
| `/contact` | `pages/contact.html` (customer request form) |
| `/admin` | `pages/admin.html` (internal: view and update requests; not indexed) |

## Editing

1. Edit the file in `pages/` (or `public/css/site.css` for styling).
2. Run `python build.py` to regenerate `public/`.
3. Commit and push in GitHub Desktop. Cloudflare redeploys automatically.

## Customer requests (D1)

- The contact form posts to `POST /api/enquiry`. The Worker validates the input, drops spam caught by a hidden honeypot field, and saves the request to the `enquiries` table with status `new`.
- `/admin` lists requests, filters by status (New, Contacted, Proposal sent, Won, Closed), saves internal notes and exports CSV. It requires the admin key, which is the `ADMIN_TOKEN` secret set on the Worker in Cloudflare.
- `GET /api/enquiries` and `PATCH /api/enquiries/<id>` are refused without that key.

## Cloudflare setup (one-off)

1. **D1:** Workers & Pages → D1 → Create database `prove-website-db`. Done: ID `6c6bac1c-b1fd-4ce4-9fd5-2c9022b5a726` is in `wrangler.jsonc`.
2. **Worker:** Workers & Pages → Create → Import a repository → `bes-energy-website/Prove-Website`.
   - Build command: *(leave empty)*
   - Deploy command: `npx wrangler d1 migrations apply DB --remote && npx wrangler deploy`
3. **Secret:** Worker → Settings → Variables and Secrets → add secret `ADMIN_TOKEN` (a long random value; share only with Steve and Mícheál).
4. **Domains:** `provecx.ca` and `www.provecx.ca` are attached by the `routes` in `wrangler.jsonc` on deploy. Email DNS records (MX, SPF, DKIM, DMARC, autodiscover) are separate and must not be changed.
