# Shini — portfolio redesign

Based on the public Shini repository (fuunshi/Shini, main snapshot 3c6f770). This is an edited local copy, not a live deployment or a pushed commit.

## Preview locally

Extract the ZIP and start a development server from the Shini directory:

```sh
python3 -m http.server 8000
```

Open http://localhost:8000/ in a browser. Links use canonical directory URLs. The separately supplied standalone HTML preview runs without a server.

## Content and design changes

- Hero: positioning and three qualitative proof points, not vanity metrics. A conceptual backend diagram distinguishes request routing, generic database persistence, Redis caching, independent message brokering, background workers and cross-cutting practices without implying a client-specific topology or prescribing a stack.
- Four detailed engineering case studies: Vigile AI, Netgap, Neurox, NewsByte. All other original projects are accessible via the archive and their detail pages.
- Compact work experience and a six-card "What I can help with" section, with a dedicated backend expertise page, categorized skills, and project-backed evidence.
- A crawlable, print-friendly HTML résumé at /resume/, reflecting documented work and selected projects. A concise, single-page ATS-oriented PDF is downloadable.
- Blog and certificate links, accessible mobile navigation, and links to the Go backend template and Machine Bootstrap repositories.
- Real screenshots, WebP derivatives, lazy loading, native HTML and no third-party animation scripts.
- CNAME and social links preserved; the CV PDF has been updated. Older JavaScript and utilities are retained for compatibility with earlier revisions but are not loaded by the new pages.
- The obsolete project count in the portfolio was replaced with "multiple production projects" pending a confirmed count/scope. The updated PDF follows this wording rather than using an outdated project count.

## SEO

The homepage targets **Backend Engineer in Nepal**, with supporting copy about Kathmandu, Python, JavaScript/TypeScript, APIs, production infrastructure and application security. Each project has a unique page title, meta description, relevant image alt text, canonical URL, and project-specific social sharing image. The architecture and all content are present in static HTML. Unlike the original JSON-fetching client-side version, this redesign uses build-time static generation. JSON is still the editing source, but crawlers and visitors receive complete HTML without executing JavaScript. The only executable JavaScript used by the published pages supports the mobile navigation and résumé print button. The standalone preview uses JavaScript to switch between embedded pages and intentionally has a noindex directive; deploy the generated Shini directory, not the preview HTML.

The build emits ProfilePage/Person and WebSite schema for the home page, collection and breadcrumb JSON-LD for the archive, and WebPage and breadcrumb schema for individual projects. Only public, supported facts are included. It also emits robots.txt and sitemap.xml, with the eleven canonical page URLs, including /expertise/ and /resume/. The expertise page targets backend engineering expertise in Nepal; specific language and framework mentions support relevant searches without defining the professional identity, while the résumé targets branded CV searches. No keyword stuffing, invented qualifications, or misleading ranking claims.

After reviewing and deploying to the domain, verify the domain in Google Search Console, submit https://pranilshrestha.com.np/sitemap.xml, inspect the home page and new case URLs, and track impressions and clicks for relevant searches. Rankings and indexing are not guaranteed. Do not add invented metrics or create multiple nearly identical keyword landing pages.

## Editing

Update content in json/projects.json, json/experiences.json, json/case-studies.json, json/expertise.json and json/resume.json and run:

```sh
python3 build.py
python3 validate.py
```

The build script generates the homepage, expertise page, résumé, archive, four case studies, other project detail pages, and discovery files. Update design and shared site content in css/style.css and build.py. No build dependencies or framework are required.

## Integration

Review the code with your current local Shini branch before merging. The ZIP includes the public October 2026 snapshot, not any uncommitted edits on your device. Do not blindly overwrite your worktree. The updated pages are already generated for static hosting.

Confirm the role, outcomes, and public-safe case study language are accurate before publishing. No customer data, internal infrastructure identifiers, uptime numbers, or unverified performance stats were added.

## Validation

Static validation checks unique titles/descriptions/canonical paths, one h1 per page, local file and anchor targets, JSON-LD parseability, and sitemap coverage across all eleven pages. JavaScript syntax checked. Responsive CSS and reduced-motion support included. The homepage and Netgap, Neurox and NewsByte case-study pages were subsequently checked in headless Chromium with JavaScript disabled; image loading and desktop/mobile overflow were checked.

## Branding and content follow-up

- The primary positioning remains secure, reliable production backend systems, with Python and JavaScript/TypeScript as the primary languages. Go, Rust, developer automation and classical NLP support this positioning. User-confirmed additional tools such as PHP/Laravel, Apache, cPanel and UI/design skills are listed as complementary capabilities instead of claiming they are central professional experience. Java and Spring Boot are not included.
- The HTML résumé reflects the portfolio and CV, including the documented BCA education dates and hackathon award. The updated PDF is a concise one-page counterpart to the HTML version.
- No employer or confidential topology details were assumed. Validate public-safe wording and credentials before publishing.
- Suggested GitHub bio: Backend engineer based in Nepal | APIs, data, production systems & application security. Use the canonical portfolio URL in the website field.
- Suggested blog description: Engineering notes on backend architecture, distributed systems, secure applications and systems programming by Pranil Shrestha.
- Add original blog posts about queues/worker failure handling, production deployment decisions, and the design of Netgap, linking the relevant case study. Add a reciprocal link from the blog to the portfolio when editing your blog profile.
- Avoid extra nearly identical SEO landing pages, headline project counts, decorative skill bars and unsubstantiated benchmarks. The static website content is the SEO deliverable; external profiles, blog posts and Search Console have not been modified.

## Screenshot provenance

- Netgap: real application screenshots captured from the official v1.0.11 Linux GUI release (Windows binaries downloaded and checksums verified, but Wine/Windows unavailable). The GUI reads an isolated synthetic demonstration database with reserved documentation IPs. No live network scan succeeded, and all demo images are identified as such. No executables or demo database are shipped in this portfolio.
- Neurox: extracted actual embedded screenshots from the user-supplied final defence PDF, figures 4.5, 4.3, 4.4 and 4.11; no authentication or MFA screens included.
- NewsByte: the exact provided WebP screenshot is used for display, with a PNG copy for social metadata.

## Final pre-deployment audit (29 December 2026)

- Checked every one of the 11 indexable pages in headless Chromium across widths of 1440, 1024, 820, 768, 390 and 320 CSS pixels (66 viewport checks). All pages returned HTTP 200 on the local server; no horizontal overflow, failed image loads, missing intrinsic image dimensions or browser exceptions were detected. Visually reviewed desktop and mobile screenshots.
- Improved headline wrapping, compact-screen archive rows and breadcrumbs, touch-friendly navigation, current-page indicators, direct case-study screenshot links and image-link accessible names. Replaced the outdated social-sharing card with the new backend-engineering brand. Added a noindex 404 page and .nojekyll for static GitHub Pages hosting.
- Automated axe WCAG 2.0/2.1 A/AA scanning at 390 px reported zero detected violations after fixes; this is not a manual accessibility certification. Keyboard and screen-reader testing on actual devices is still recommended.
- The homepage HTML/CSS/navigation script total about 53 KB uncompressed. All case-study photos have dimensions and use WebP where available; no third-party scripts or webfont downloads are required. These are local observations, not a measured live Core Web Vitals result.
- External link audit: checked 21 distinct HTTP(S) URL variants. Removed ArtOurs' confirmed dead PythonAnywhere demo (404), leaving the code and project screenshots intact. Normalized GitHub and blog URLs. The Geek Tech Solutions domain returned 503; LinkedIn, LeetCode and TryHackMe rejected or rate-limited the automated requests. Verify those four manually. All remaining checked URL variants returned 200 (including redirects).

### Deployment checklist

1. Review the case-study statements, experience dates and claims, and permission to publish the company/project screenshots. Confirm that the updated downloadable CV and the more detailed HTML résumé are both accurate; verify the historic performance estimates and preferred contact information.
2. Commit the Shini source and workflow to the existing `main` branch, not the offline preview. In Settings → Pages, select GitHub Actions as the publishing source while keeping the existing custom domain. The workflow builds a fresh artifact, validates it and publishes it. Preserve your existing branch changes.
3. Confirm HTTPS and your preferred canonical host are enforced; verify the noncanonical hostname redirects to `https://pranilshrestha.com.np/`. Check actual production responses from the homepage, /expertise/, /resume/, /archive/ and project URLs; a nonexistent route must return HTTP 404 rather than 200.
4. In Search Console, submit the sitemap and use URL Inspection on the home, expertise and résumé pages plus case studies. Check that Google can crawl and chooses the expected canonical URLs.
5. Run PageSpeed Insights once deployed, and monitor real Core Web Vitals (LCP, INP, CLS) and indexing when sufficient traffic/history is available. Chromium viewport checks here cannot replace real-device Safari/Firefox or network measurements.
6. Align LinkedIn, GitHub and blog profile titles and links with "Backend Engineer in Nepal"; write original engineering posts that naturally link to your relevant case studies. These efforts can improve discoverability and credibility; rankings cannot be guaranteed.

## CV update (29 December 2026)

The downloadable PDF is now a one-page A4, selectable-text résumé, using a single reading column, standard section headings and embedded sans-serif fonts. It emphasizes backend engineering and production ownership, prioritizes the current Vigile AI responsibilities, and includes Netgap, Neurox and NewsByte. The original public PDF's recruiter email, phone number and location are retained, along with previously documented dates and the historical 40% and approximately 20% improvements (review before submission). The website continues to expose its broader HTML résumé. No new numerical outcomes or exact production-project counts were invented. PDF extraction and visual rendering were verified; compatibility with every applicant tracking system cannot be guaranteed.

## Automated GitHub Pages deployment

The workflow at `.github/workflows/deploy-pages.yml` builds on every push to `main` and every pull request targeting `main`. It supports manual runs. Pull requests only build and validate; workflow runs on the original repository's main branch upload and deploy the artifact after validation. It uses GitHub-provided permissions, not a personal access token.

One-time setup: in the existing fuunshi/Shini repository, open Settings → Pages and set Build and deployment → Source to **GitHub Actions**. Keep the custom domain `pranilshrestha.com.np` and Enforce HTTPS. If the `github-pages` environment has branch protection rules, allow deployments from main. Existing DNS records need not change. With Actions deployment, custom domain configuration is maintained in repository settings; the CNAME file is retained for compatibility, not used to configure the domain automatically.

The build job executes:

```sh
python build.py --output _site
python validate.py --site-dir _site
```

It builds into a new output directory and copies only public asset, CSS, image and client script directories, CNAME and favicon. Python, JSON and repository files are not included in the published artifact. New or changed project pages are rendered from JSON, and deleted project pages are not carried over from old generated HTML. When removing a project, also remove references in the résumé, expertise and featured list (if applicable); validation deliberately fails on inconsistent content. The output folder must be new or empty; `_site/` and Python caches are ignored by Git.

After setup, edit JSON, commit and push normally. No local build or generated HTML commit is required for Actions deployment. A failing build or validation stops the deployment so the previous successful website remains live. If desired, keep the existing in-place `python build.py` and `python validate.py` workflow for local preview, or use a clean `_site` folder.

To install the release from the downloaded archive, extract all of it, including the shell script and both Git patches outside the Shini folder. Run `bash /path/to/install-shini.sh` from your authenticated local Shini Git Bash shell. The script checks the intended remote, requires a clean synchronized main branch, applies a checked patch instead of blindly replacing files, prints the staged changes, and requires you to type DEPLOY before committing and pushing. If neither patch matches, it stops for a manual merge. It never force-pushes or changes credentials.
