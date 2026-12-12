# AED Sim website

[https://aedsim.com](https://aedsim.com)

<img alt="Screenshot of AED Sim" src="static/screenshots/1.jpg" width="300">

## Develop

```sh
mise install       # Hugo, Node, cspell, markdownlint, lychee
mise run dev       # https://as.dev.gshaw.ca with live reload
mise run check     # build, spell check, markdown lint, internal links
```

Deploy with `mise run deploy`. It runs dotfiles' `site deploy`, which refuses unless you're on a clean `main` with nothing newer on GitHub or in a scratch worktree of `origin/main`, then checks, pushes, waits for Workers Builds and runs `mise run verify`. `mise run deploy-status` says whether `main` is live. The rule is in [Workshop's deploy note](https://github.com/gshaw/Workshop/blob/main/Tooling/deploy.md).

## Powered By

- Domain Register: [Namecheap](https://www.namecheap.com)
- DNS: [Cloudflare DNS](https://www.cloudflare.com/dns/)
- Hosting: [Cloudflare Workers](https://workers.cloudflare.com), static assets, built by Workers Builds
- Build System: [Hugo](https://gohugo.io)
- CSS: [Pico.css](https://picocss.com)
