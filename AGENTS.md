<!-- The app ID's prefix and the team ID, both Apple's. cspell:ignore XETZ DYUE -->

# Agent Notes

Background for AI agents working in this repo.

## What this is

The marketing site for AED Sim, an AED simulator for iPhone and iPad, live at
[aedsim.com](https://aedsim.com). A Hugo site served by a Cloudflare Worker (`aedsimulator-website`) that has no script, only
the built files. The app itself lives
in a separate repo, `AEDSim`.

**The repo and the site are both public.** Anything committed here is published.

Keep it minimal. Don't add a theme, Hugo modules, pages or build steps unless asked. Every
template is in `layouts/`, `static/style.css` is the only styling, and `static/site.js` is
the only script.

## Commands

```sh
mise run dev       # https://as.dev.gshaw.ca, hugo on :4080 with live reload
mise run check     # build + spell + markdownlint + internal links
mise run deploy    # guard, check, push, wait for the build, verify
mise run verify    # curl the live site
mise run deploy-status  # is main live?
mise run privacy   # rebuild content/privacy.md from the app repo's policy
mise run shots     # rebuild the screenshots, link previews, movies and tick from the app
```

**The dev URL is `https://as.dev.gshaw.ca`**, on the Mac and the phone over the tailnet.
Caddy on lagoon forwards it to :4080, so give Gerry that URL to try a branch, never a
`ts.net` address or a port. One server owns it: `devhost serve as`, run from your
checkout, stops whatever holds :4080 and runs the dev task there as a launchd job that
outlives your session (a background command stops at 2 hours). `devhost stop as` ends it.
How it works: Workshop's `Tooling/one-dev-url.md`. Hugo's own server doesn't serve
`/privacy.html` at `/privacy` as Cloudflare does, so there `layouts/_partials/href.html`
and the link render hook keep the `.html`.

**Read the counts, not just the exit code.** lychee prints `N OK` and cspell
prints `Files checked: N`. A green run over zero files checked nothing. `privacy-check`
says "not checked" where there is no AEDSim checkout, as on GitHub Actions.

## Deploys

Workers Builds builds every push. `main` runs `hugo` and `wrangler deploy` to
production; any other branch runs `wrangler preview`, which gives it a Preview URL
(`https://<branch>-aedsimulator-website.gerry-shaw.workers.dev`) and a comment on its PR.
`wrangler.jsonc` serves `public/` with no script. The build runs
`hugo --cleanDestinationDir --panicOnWarning`, and the two build triggers each set
`HUGO_VERSION`, so a Hugo bump means changing `.mise.toml` and both triggers together.
`--panicOnWarning` makes a deprecation fail the build rather than scroll past.

**Deploy with `mise run deploy`**, never a bare `git push` to `main`.
It runs `site deploy aedsimulator-website --push`, dotfiles' command, so only on Gerry's Mac. Its
guard refuses unless the tree is clean and is `main` with `origin/main` not ahead, or a
detached HEAD at `origin/main`. Then it runs `check`, pushes, waits for the "Workers
Builds: aedsimulator-website" check run on the commit and runs `verify`. A merged PR also deploys, since Workers Builds deploys every push to `main`. The
rule and the list of sites are in
[Workshop's deploy note](https://github.com/gshaw/Workshop/blob/main/Tooling/deploy.md).

Bunter deploys with `mise run deploy`.

GitHub Actions runs `mise run -c check` on pushes and PRs. It doesn't block Cloudflare.

## Layout

- `hugo.toml` holds the site name, description, icon, link preview, App Store link, the
  two prices, copyright start year and author, and each language. The layout reads them;
  don't hard-code them in HTML.
- `layouts/baseof.html` is the page shell: the header with the language menu, and the
  footer. `layouts/_partials/head.html` has the meta and Open Graph tags; a page can
  override the description with `description:` and the preview image with `ogimage:` in
  front matter.
- While `hugo.toml` has `beta`, every App Store badge is "Coming soon" with a Try the Beta
  button, the QR code is hidden, and Support says it is for version 4. Delete that line the
  day 4.0 is released.
- `layouts/home.html` is the home page. Its words are in `i18n/<lang>.toml`, and
  `content/_index.md` holds only its title.
- `content/`: `_index.md`, `support.md`, `privacy.md`, `remote.md`, `404.md`, each also
  as `<page>.<lang>.md`. `uglyURLs` keeps pages at `/privacy.html`, as before; Cloudflare
  serves them at `/privacy`, the canonical URL.
- **`content/privacy.md` is generated. Never edit it.** Change `Docs/privacy-policy.md`
  in the AEDSim repo, merge it, then run `mise run privacy` here and translate the change
  into each `privacy.<lang>.md`, setting its `updated:` to match. `mise run check` fails
  on the Mac when the page and the policy differ, and everywhere when a translation's
  `updated:` is behind.
- `content/devlog.md` is Gerry's dev log, in English only, newest first. Its 2023 entries
  are his own notes: leave their wording and typos alone. Later entries are written from
  the AEDSim repo's commits and pull requests in the same style, and say so. Checks skip it.
- `static/style.css` is the look, light and dark by the reader's setting. Its colors are
  the app's: the orange background, the AED's dark panel and its display.
- `static/site.js` does two things, on the home page. It swaps the browser's movie controls
  for one play button: Safari's are laid out for square corners, and the phone's round ones
  cut them off. A tap plays or pauses, and the poster comes back at the end. With no script
  the browser's controls stay. And the metronome's pills play
  `static/metronome.wav`, one tick cut from the app's own recording, at the app's three
  tempos. Sound never starts by itself. It plays through an audio element, as the movie
  does, and not Web Audio: Gerry heard the movie and not a Web Audio beat, and an iPhone's
  silent switch mutes Web Audio. The script builds two minutes of ticks as a WAV in memory
  and loops it, so a tap must find the tick already loaded.
- The mode pills need no script: they are radio buttons, and `:has()` shows the checked
  one's picture. They rest on Manual until a tap. Nothing cycles by itself: Gerry chose that.
- `static/screenshots/<lang>/`, with the movie and its poster, and `og.<lang>.jpg` are built
  by `scripts/shots.py` from the app's raw 4.0 captures in `~/Developer/AEDSim.screenshots`:
  the app's own screens with no backdrop or caption. The page draws the phone around
  them in CSS and writes the captions as text. Keep the app's own look: no redrawn
  device faces, and never the Desert background, which 4.0 removed.
- Each language has its own movie, in its own voice: Gerry wants the page to show the 18
  languages, not claim them. It is the recorded rescue, `raw/rescues/<lang>.mp4`, at the
  phone's full height, where the store's movie crops the screen to make room for a caption.
  English keeps the cuts and the sound of the store's `en-US/preview.mp4`, which Gerry
  approved. For the others the script runs `AppStore/media/movie.sh` from the AEDSim repo's
  `origin/main` and takes its cuts and its sound. It stops when a movie and the store's
  differ. `movieNote` in `i18n/` gives the length: 28 seconds in English, and 29 to 30 in the
  others.
- Six captures are the store's, listed in the AEDSim repo's `Docs/build-pipeline.md`.
  `automatic` and `timer` are this site's, for the mode pills, shot the same way as the
  store's `manual` on an iPhone 18 Pro Max, with `-remoteDemoStep analyze -mode automatic`
  and `-remoteDemoStep performCPR -mode timer` in place of its step and mode.
- `data/prompts.toml` lists the app's 18 languages and what the display shows at Push
  Shock in each, copied from the app's `Localizable.strings`.
- `static/` is otherwise published as it is: icons, the QR code and the heart trace.
- `/remote` is where the code on an AED's screen points, so its path can't change. The app
  opens the link itself, because `static/.well-known/apple-app-site-association` names the
  app and that path; a phone without the app gets `content/remote.md`. `static/_headers`
  gives the file the JSON type Apple asks for. The app's ID starts with `6CM69XETZ7`, a
  prefix from before team IDs: with the team ID, `CHT6DYUE9B`, the link never opens the app.
- `public/` is build output and `tmp/` is scratch; both are gitignored.

## Languages

The site is in the app's 18 languages, with Hugo's multilingual mode: English at `/`,
each other under the app's code in lowercase, such as `/de/`, `/pt-br/` and `/zh-hans/`.
A language is:

1. `[languages.<lang>]` in `hugo.toml`, in the app's order, with its `locale` (the app's
   code, such as `pt-BR`), label, description, `ogimage` and Apple's badge name. An
   unknown badge name gets the English badge with a 200, so look at it: Norwegian is
   `no-no`, not `nb-no`.
2. `i18n/<lang>.toml` and each `content/<page>.<lang>.md`. `content/404.<lang>.md`
   needs `url: /<lang>/404.html`.
3. `mise run shots` for its screenshots and link preview.

The language menu lists each page's other languages, with no redirect by browser
language. `mise run check` fails when a page or an i18n key is missing in a language
(`scripts/languages.sh`, and Hugo's `--printI18nWarnings`). cspell checks English only.

Take the words from the AEDSim repo before writing new ones: the listing in
`AppStore/metadata/`, the screenshots' captions in `AppStore/media/captions/` and the
app's own `Localizable.strings`, which has each language's name for the badge, the
remote and every setting. Follow its `Docs/localization.md`: AED Sim and Instructor
Remote stay in English, and no language says donate or tip. No native speaker has
checked any translation, so every translated page says it is a draft and that the
English one counts. Never call a language reviewed.

A Japanese or Chinese heading's line breaks are placed by hand, as `\n` in its i18n
string. A number and its currency sign are joined by a no-break space.

In the AEDSim repo, Spanish reads `es-MX.json` (the same as `es-ES.json`), French
`fr-FR.json`, Dutch `nl-NL.json` and Norwegian `no.json`, with `nb` for its strings and
captions.

Hugo doesn't run template code inside Markdown files: a loop over data goes in a
shortcode in `layouts/_shortcodes/`. A link with spaces needs angle brackets:
`[text](<mailto:x?subject=A B>)`.

## Writing

- Every claim must match the released app: check it against the AEDSim repo on
  `origin/main`. The CPR guidelines line (`guidelines` in `i18n/`) is the App Store
  listing's, checked against the 2025 AHA guidelines in September 2026; check again when
  the app or the guidelines change.
- Prices are in US dollars and say so: the App Store shows each reader their own.
- Say "automated external defibrillator", not "automatic".
- The home page's reviews (`data/reviews.toml`) are real App Store reviews in their writers'
  own words. Never write, edit or translate one. Leave out any that praises something the app no
  longer does, or says it saved a life: AED Sim is for training only.

## Suppressions

Suppress a check inline, with a reason, in the file that provoked it:
`<!-- cspell:ignore word -->` or `<!-- markdownlint-disable-next-line MD0xx -->`. Move a
word to `cspell.config.yaml` only once a second file needs it.

## Branches, issues and PRs

- Branch names are flat and short: `<issue>-<slug>`, no `claude/` prefix.
- Issue and PR bodies aren't hard-wrapped.
- Squash-merge only.
- Mockups and PR screenshots: redline, per [Docs/mockups.md](Docs/mockups.md). Shown
  inline, never a Claude Artifact.
