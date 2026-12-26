# Cloudflare-first preview plan (no deploy in this PR)
# Static hosting already set. Run max through Cloudflare:
# 1. Pages Git integration per repo (Gregg OAuth tap, selected repo only) OR
# 2. wrangler-action pinned: cloudflare/wrangler-action@953926a2e2182532811c01a25e53647d93bf07c0 # v4.1.3
#    with scoped API token (Pages Edit only) + account id in GitHub secrets - Gregg creates token.
# Preview deploys on PR, production only on main + Gregg word. Vercel = overflow/preview only, Hobby commercial limits.
# Workers AI / D1 / KV / R2 free tiers: inventory in pilot report, enable per-project, spend alerts on.
