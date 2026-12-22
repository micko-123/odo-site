# odo-site

Odo's public website, served by GitHub Pages at **https://micko-123.github.io/odo-site/**.

| Page | URL | Source |
| --- | --- | --- |
| Home and help | `/odo-site/` | `index.html` (edit here) |
| Privacy Policy | `/odo-site/privacy/` | `docs/PRIVACY_POLICY.md` in the app repo |
| Terms of Service | `/odo-site/terms/` | `docs/TERMS_OF_SERVICE.md` in the app repo |

The app's Settings → About opens the privacy and terms pages (`AppConfig.privacyPolicyUrl` and
`AppConfig.termsUrl` in the app). The Play listing names `https://micko-123.github.io/odo-site/` as Odo's
website.

There is no `config.json`: Odo makes no network calls except AdMob, so the app reads nothing from this site.
`app-ads.txt` lives at the root of the domain, in the `micko-123.github.io` repository, and covers every app
on the same AdMob account.

## Updating the legal pages

Keep this folder next to the app repo (`…/2000/odo` and `…/2000/odo-site`).

1. Edit `docs/PRIVACY_POLICY.md` or `docs/TERMS_OF_SERVICE.md` in the app repo, and change its date.
2. Here: `python build.py`. It copies both files into `legal-src/`, builds `privacy/index.html` and
   `terms/index.html` (leaving out the Data safety notes after the policy's `---` line), and stops if a
   `[PLACEHOLDER]` or `DRAFT` is left anywhere, `index.html` included.
3. Commit and push. GitHub Pages updates in a minute or two.

## First-time setup (done once)

```bash
cd odo-site
git init -b main
git add .
git commit -m "Odo website: privacy policy, terms of service and help"
gh repo create micko-123/odo-site --public --source . --push
gh api -X POST repos/micko-123/odo-site/pages -f "source[branch]=main" -f "source[path]=/"
```

Then open https://micko-123.github.io/odo-site/privacy/ to check it.
