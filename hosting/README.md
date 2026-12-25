# Publish HatXOR on its own origin

Use a dedicated Vercel project at `hatxor.stevenhatzakis.com`. Link there with a normal anchor from the main site. Keep the link free of campaign tags. Avoid an iframe, reverse proxy through the existing app, shared layouts, middleware and service workers. The static project has no WordPress or React dependency. The two self-contained downloads retain their published 7.7.0 hashes.

## Prepare the six files

From the HatXOR repository root, use a new destination each time.

```sh
python3 -B hosting/check.py
python3 -B hosting/build.py ../HatXOR-site
```

The builder refuses to merge into an existing directory. The default destination without an argument is the ignored local folder `hatxor-site/`. The template in `hosting/` contains placeholders. Deploy only the generated project.

| Path | Purpose |
| --- | --- |
| vercel.json | Host configuration and script hashes |
| public/index.html | Front page: the guided-journeys app (built from prototypes/journeys/). Proofs are simulated. Not a release file |
| public/download.html | Script-free download-and-verify page, also at `/download` |
| public/hatxor_v7_8.html | Complete workbench, shared by both buttons |
| public/hatxor_verify_v7_7.html | Standalone entropy verifier |
| public/SHA256SUMS-7.8.0.txt | Only the two HTML downloads |

Keep the bytes unchanged. Avoid line-ending conversion, minification, HTML rewriting and injected banners. The landing page uses the browser download attribute. If the browser opens the HTML instead, save the original file with the link's download option and check its digest. The online and downloaded workbench both handle **disposable examples only**.

## Deploy from the public repository

`/verify` redirects to the standalone verifier, so the short address always opens the current file under its own CSP. `/download` redirects to the download page. `/journeys` and the old prototype file name redirect to the front page.

The public repository's root `vercel.json` runs `python3 -B hosting/build.py hatxor-site` on Vercel and serves only `hatxor-site/public` with the headers above. Import the repository, select **Other**, and leave the build command, output directory and root directory unset so the file controls them. After changing either HTML file, regenerate it with `python3 -B hosting/build.py --repo-config`. `hosting/check.py` fails while it is stale.

## Configure the host

1. Put just the generated project in a fresh repository with no inherited history. Connect that repository to a new Vercel project. Select **Other**, leave the overridden build command blank, and use **public** as the output directory. Keep `vercel.json` at the project root. See [Vercel static builds](https://vercel.com/docs/builds/configure-a-build) and [configuration](https://vercel.com/docs/project-configuration/vercel-json).
2. Disable the [Vercel Toolbar](https://vercel.com/docs/vercel-toolbar/managing-toolbar) for preview and production. Leave Web Analytics, Speed Insights, tag managers, third-party integrations and script injection off. Exclude this hostname from CDN script injection and HTML transforms. Avoid sharing parent-domain cookies. A separate registrable domain provides stronger cookie isolation if needed.
3. [Add the subdomain](https://vercel.com/docs/domains/working-with-domains/add-a-domain) to the new project. Follow the DNS value Vercel provides for that hostname. Leave the apex and www records alone.
4. Test the production hostname before linking it from the main site. Open a clean browser profile with extensions disabled. Inspect Network and Console on the landing page, workbench, Classic lab and verifier. Check for injected scripts, analytics requests, CSP errors and unexpected redirects. Download both files and verify them again offline. Repeat after each deployment.

```sh
python3 -B hosting/check.py https://hatxor.stevenhatzakis.com
```

This optional live check requests only the five public paths including both forms of the index. It compares bodies to a fresh local build and checks security headers. It rejects redirects. The optional `python3 -B hosting/browser_test.py` uses Playwright Chromium and simulated headers locally. It requires Playwright and its browser binary.

## Trust and publication

The hosted CSP limits execution to bundled scripts by hash, including the three embedded map scripts. The index permits no scripts. Response headers do not travel with a downloaded file. A compromised host can change headers, files and checksums together. Publish an authenticated checksum manifest separately, ideally signed with a release key whose fingerprint readers can verify independently. Server access logs, extensions and a compromised device remain outside the page's control.

For public review, prepare a separate source repository from a clean snapshot after reviewing licenses, history, fixtures and private data. Include the exact build inputs, dependency notices, tests and a tagged build recipe. Compare the rebuilt HTML against the shipped hashes. A download repository alone does not establish source reproducibility. The current builder packages release files. It does not compile the workbench.
