# barellar.github.io

Personal site of Daniel Emenike, application security engineer: <https://barellar.github.io>

Plain HTML, CSS and JavaScript with no build step.

- `index.html`: content
- `styles.css`: layout, light and dark colours, responsive rules
- `script.js`: mobile menu
- `favicon.svg`: tab icon
- `demo.js`: the interactive request demo on the home page
- `daniel-emenike.jpg`: profile photo
- `preview.png`: image shown when the link is shared
- `writeups/`: write-ups
- `labs/object-authorization/`: the runnable API behind the first write-up (`python3 -m unittest -v`)

## Preview locally

```bash
python3 -m http.server 8080
```

GitHub Pages publishes the `main` branch. The page sets a Content-Security-Policy that blocks inline scripts and styles, so keep both in their own files.

When you change `styles.css` or `script.js`, raise the `?v=` number on its link in every HTML page so returning visitors do not get a stale cached copy.
