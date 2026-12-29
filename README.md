# barellar.github.io

Personal site of Daniel Emenike, application security engineer: <https://barellar.github.io>

Plain HTML, CSS and JavaScript with no build step.

- `index.html`: content
- `styles.css`: layout, light and dark colours, responsive rules
- `script.js`: mobile menu
- `favicon.svg`: tab icon

## Preview locally

```bash
python3 -m http.server 8080
```

GitHub Pages publishes the `main` branch. The page sets a Content-Security-Policy that blocks inline scripts and styles, so keep both in their own files.

When you change `styles.css` or `script.js`, raise the `?v=` number on its link in `index.html` so returning visitors do not get a stale cached copy.
