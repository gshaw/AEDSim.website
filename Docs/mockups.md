# Mockups and PR screenshots

Use [redline](https://github.com/gshaw/redline), the `redline` skill. Rounds live in
`tmp/mockups/<topic>/`, which is gitignored.

## Real screens

The pages are the mockup: build the change on a branch and dump the running site.

```sh
devhost serve as        # the branch at https://as.dev.gshaw.ca, hugo on :4080
redline dump tmp/mockups/<topic> home http://127.0.0.1:4080/ 1280
redline dump tmp/mockups/<topic> home-de-phone http://127.0.0.1:4080/de/ 390
```

Hugo's own server needs `.html` on a page: `/support.html`, `/de/privacy.html`. A dumped
page keeps loading its styles and images from the server until the round is shot.

## What to shoot

- Desktop at 1280, phone at 390 with `"frame": "phone"`.
- Light and dark: the site follows the reader's setting, and redline shoots in light. For
  a dark shot, pass the stylesheet's dark rules to `r.write` as `extra_css`, without
  their media query (below). Say the mode in each shot's title.
- English and one other language. German has the longest words, Japanese the line breaks.

## In `build.py`

<!-- cspell:ignore finditer -->

```python
def dark():
    css = (ROOT / "static/style.css").read_text()
    out = []
    for m in re.finditer(r"@media \(prefers-color-scheme: dark\) \{", css):
        i = j = m.end()
        depth = 1
        while depth:
            depth += (css[j] == "{") - (css[j] == "}")
            j += 1
        out.append(css[i:j - 1])
    return "".join(out)

r.write("b-home-de-dark", s, extra_css=dark())
```

- Take `loading="lazy"` off the dumped page, or a full-page shot has empty phones.
- A pin can't sit on an `<img>`: mark the heading or the block beside it.
- redline's own sheet styles `.phone`, `.browser` and `.sheet`, and it loads after the
  site's. Keep those names out of `static/style.css`: the page's phones are `.iphone`.
- The language menu has 3 languages. To show it at 18, fill its list from
  `data/prompts.toml`, open the `details`, and say in the shot's lead that 15 are added.

## Cast

The site shows no person's data. Its screenshots come from the app's own captures, whose
AED is Blue Heron and whose instructor is Sam.
