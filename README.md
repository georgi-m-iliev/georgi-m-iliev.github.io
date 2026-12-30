# georgi-m-iliev.github.io

My website and resume, built with [Hugo](https://gohugo.io/) and hosted on GitHub Pages. The same page has two layouts: a wide one for screens and an A4 one for paper.

## Updating it

Edit [`data/resume.toml`](data/resume.toml) and push to `main`. The page is rebuilt and published automatically.

| What | Where |
| --- | --- |
| All text, links and sections | `data/resume.toml` |
| Photo | `assets/images/photo.jpg` |
| Order of sections | file order on paper, `web_order` on the website |
| Shared colours and fonts | `assets/css/base.css` |
| Website design | `assets/css/web.css` |
| Paper design | `assets/css/print.css` |
| Icons | `assets/icons/` ([Bootstrap Icons](https://icons.getbootstrap.com/)), used by `icon` in the data file |
| Commit wall | `layouts/_partials/wall.html`, data from `contributions.graphql` |
| Page structure | `layouts/home.html` and `layouts/_partials/` |

## Adding a section

Copy a `[[main]]` block. Only `title` is required:

```toml
[[main]]
title = "Volunteering"
web_order = 2

  [[main.entries]]
  title = "Company"
  subtitle = "Team or product"
  url = "https://example.com"
  location = "Sofia, Bulgaria"
  role = "Software Engineer"
  period = "2025 - Present"
  bullets = ["Did something **impressive**"]
```

For several positions at one company, use `[[main.entries.roles]]` as in the Experience section.

## Previewing locally

```bash
hugo server
```

The commit wall in the header needs `data/contributions.json`, which the deploy workflow fetches on every push and every night. It is not stored in the repository, so the wall is hidden locally until you fetch it (in Git Bash, with the [GitHub CLI](https://cli.github.com/) signed in):

```bash
gh api graphql -F query=@contributions.graphql -f login=georgi-m-iliev --jq '.data.user.contributionsCollection.contributionCalendar' > data/contributions.json
```

GitHub pauses the nightly run after 60 days without activity in the repository. Any push, or "Enable workflow" in the Actions tab, starts it again.

## Exporting a PDF

```bash
python render.py -o cv.pdf --arg phone="+359 ..." --arg email="me@example.com"
```

Needs Python 3, Hugo, and Chrome, Edge or Chromium. Both arguments are optional:

- `phone`: without it, the phone line is left out, just like on the public site.
- `email`: without it, the public address from `data/resume.toml` is used.

The values are never written to the repository or to `public/`.

Printing the public page from the browser (Ctrl+P, "Save as PDF") also works, with the public details only.

## One-time setup

In the repository settings, under Pages, set **Source** to **GitHub Actions**.
