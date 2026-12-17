# Surfbooker release candidate · 14 December 2026

Use release-consolidation-2026-12-14 for development and this branch's MASTER-DEVELOPMENT-BACKLOG.md. PR #4's audit work was merged locally with both parents retained. Cursor is in the audit ancestry. Keep GitHub Pages on its current branch pending approval.

## Source and release boundary

The tracked static tree is the editorial source. Preserve its preview noindex, robots and CNAME. Never publish that tree to production. The candidate replaces the legacy page-generation pipeline with a clean export. Do not run the old accommodation, location, SEO or tidy jobs against it. Reconcile any future research or template edits through reviewed source diffs. The old scripts and research remain in the rollback repository. The Netlify functions, Places configuration, headers, robots policy and relevant legacy redirects were taken from SurfbookerUK/Surfbooker at 76b9649d2f28f7a5057bdbb5b4b20833395d5133. Carrick Dhu Holiday Park and Emmaus Guest House were recovered in that import and are held from this release.

Run from a clean Git checkout with Python 3.12. Stage new assets first. The build only reads tracked paths.

    python3 tools/release.py && python3 tools/verify_output.py
    python3 tools/browser_test.py

The last command requires Playwright, Chromium on PATH and lxml. It serves local files in memory and intercepts POSTs, analytics and third-party traffic. External maps, ratings, fonts, email routing and Netlify responses need separate verification. Compare the SHA-256 digest from verify_output across clean checkouts. Never upload a stale dist directory after a failed command.

Only dist is a production artifact. The candidate netlify.toml refuses indexable builds outside production/main on Netlify. Keep preview on a separate, restricted workflow. Fistral Beach Hotel and Spa (including the -2 alias), The Esplanade Hotel, and New Dawn Organics have no published redirects, files, cards or sitemap records. Do not restore them, the hotel photo assets or Quiksilver photos without written approval. The candidate uses the existing licensed Fistral image instead. Check the independent output guard whenever aliases change. Carrick Dhu Holiday Park (`/accommodation/stays/carrick-dhu-holiday-park/`) and Emmaus Guest House (`/accommodation/stays/emmaus-guest-house/`) are held as plain 404s: no page, card, sitemap record or redirect. The operator of Carrick Dhu Holiday Park asked on 16 November 2026 not to be included. The Emmaus Guest House owner emailed on 12 November 2026 to say they no longer operate as a B&B and asked not to be listed. The Carrick (`/accommodation/stays/the-carrick/`) is a separate live property and stays published.

## Before cutover

1. In surfbooker-new, record the actual linked repository, branch, deploy ID, SHA, build overrides, Forms detection and notification routing. Save the known good deploy for immediate rollback. Compare any newer production changes with this release. Review external services, HTTP redirects and accessibility with real fonts loaded.
2. Obtain David's final approval. Keep the old production repository and its branch intact. Before switching main, isolate GitHub Pages on a protected preview branch with required reviews, no force pushes and no automatic production deploys. Check preview robots, CNAME and the held pages. Protect main with required clean-build, output and browser checks.
3. Only with approval, use the reviewed commit under dcdiamondsco, ensure the build command and dist publish directory apply, restrict branch builds, preserve domain, functions, form handling and runtime variables. Verify the published SHA, HTTP headers, legacy redirects, sitemap and held URLs (404). Confirm delivery of approved test enquiries and monitor Search Console.
4. On regression stop automatic builds, restore the recorded Netlify deploy and original repository/branch/build settings, verify the domain, redirects and forms, and record the rollback in the Hub. Do not delete the prior repository.
