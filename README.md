# Kabir Kang’s academic homepage

A static homepage for [kabirkang.com](https://kabirkang.com/). The build uses Python 3.9+ and the standard library. It emits HTML, CSS, assets, and a small optional clipboard enhancement into `dist/`.

## Develop locally

Run these commands from the project directory.

```sh
python3 build.py
python3 -m http.server 8765 --bind 127.0.0.1 --directory dist
```

Open [http://127.0.0.1:8765/](http://127.0.0.1:8765/). Rerun the build and refresh after editing. You can also open `dist/index.html` directly for a file-based preview.

## Build for production

```sh
python3 build.py
```

Serve the contents of `dist/` from the domain root. The CV is served at `/cv.pdf`, and the CV link downloads it as `Kabir_Kang_Academic_CV.pdf`.

## Update content

- Publications are in `content/publications.json`. Add records newest first. Copy the official citation into a `.bib` file under `assets/`, and set its filename in `bibtex`. Set `figure` only when you have an actual figure asset and meaningful alt text. Set `poster` only when you have the poster itself.
- Projects, presentations, education, and engineering experience are in `content/research.json`, `content/talks.json`, `content/education.json`, and `content/experience.json`.
- In `content/site.json`, update `updated` to the revision date. Set `applicationNote` to `null` when the application cycle is over. Add a `scholar` URL when you have verified your profile.

```sh
${EDITOR:-vi} content/publications.json
${EDITOR:-vi} content/site.json
python3 build.py
```

### Replace the CV

```sh
cp /path/to/Kabir_Kang_Academic_CV.pdf assets/cv.pdf
python3 build.py
```

### Add a headshot

```sh
cp /path/to/headshot.webp assets/headshot.webp
${EDITOR:-vi} content/site.json
python3 build.py
```

Set `headshot` to an object such as `{"src":"headshot.webp","alt":"Kabir Kang","width":480,"height":600}`, using the actual pixel dimensions. The layout automatically adds a portrait column on larger screens.

## Deploy after approval

Use GitHub Pages in the existing public repository. The repository already has a CNAME for `kabirkang.com`. The workflow builds and deploys on manual dispatch from `main`.

The first time, clone the existing repository and copy this project into that checkout. This preserves the repository history. With this draft at `~/personal-website`, run the following from a directory that has no `personal-website-deploy` checkout.

```sh
git clone https://github.com/KabirKang/personal-website.git personal-website-deploy
rsync -a --exclude=.git --exclude=dist --exclude=__pycache__ ~/personal-website/ personal-website-deploy/
cd personal-website-deploy
python3 build.py
git add .github .gitignore README.md assets build.py content index.template.html
git diff --cached --stat
git commit -m "Build academic research homepage"
git push origin main
```

In the repository’s **Settings → Pages**, choose **GitHub Actions** as the source. Run the **Deploy academic homepage** workflow from the Actions tab or run these commands with an authenticated GitHub CLI.

```sh
gh workflow run pages.yml --ref main --repo KabirKang/personal-website
gh run list --workflow pages.yml --repo KabirKang/personal-website
```

After updates, commit and push the edited source files, then run the workflow again.

## Connect the domain and redirect www

1. In GitHub account **Settings → Pages**, verify ownership of `kabirkang.com` using the TXT record GitHub provides.
2. In repository **Settings → Pages**, set **Custom domain** to `kabirkang.com`, or confirm the existing setting.
3. At the DNS provider, compare existing records to the values below. Keep unrelated records such as MX and verification TXT records.

   | Host | Type | Value |
   | --- | --- | --- |
   | `@` | A | `185.199.108.153` |
   | `@` | A | `185.199.109.153` |
   | `@` | A | `185.199.110.153` |
   | `@` | A | `185.199.111.153` |
   | `www` | CNAME | `kabirkang.github.io.` |

4. Once GitHub issues the certificate, enable **Enforce HTTPS**. GitHub Pages redirects `www.kabirkang.com` to the apex domain when both DNS entries point to Pages and the custom domain is set to the apex.

```sh
dig +short kabirkang.com A
dig +short www.kabirkang.com CNAME
curl -fsSI https://kabirkang.com/
curl -sSI https://www.kabirkang.com/
curl -fsSI https://kabirkang.com/cv.pdf
```

The www response should redirect to `https://kabirkang.com/`. See the [GitHub Pages custom domain guide](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site).
