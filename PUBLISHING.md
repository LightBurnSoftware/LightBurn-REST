# Publishing the docs

apidocs.lightburnsoftware.com is versioned. [Zensical](https://zensical.org/)
builds the site, and [mike](https://github.com/squidfunk/mike) publishes each
version into its own folder on the `gh-pages` branch. Cloudflare Pages serves
that branch. GitHub Actions (`.github/workflows/docs.yml`) does the publishing:
nobody runs mike by hand.

| You push | Published as | `latest` |
|---|---|---|
| a commit to `main` | `dev` | unchanged |
| tag `v1.2.0` | `1.2` | moves to `1.2` if it is the newest tag |
| tag `v1.2.1` | `1.2` (replaces it) | moves to `1.2` if it is the newest tag |
| tag `v1.0.3` while `v1.2.0` exists | `1.0` (replaces it) | unchanged |

Patch tags share their minor version's folder, so the version switcher shows
`1.2`, not every patch.

## Release a new version

Merge everything for the release to `main`, then tag the merge commit:

```bash
git switch main && git pull
git tag -a v1.2.0 -m "Docs for REST API 1.2"
git push origin v1.2.0
```

Tags are not pushed by a plain `git push`: name the tag. Never move or reuse a
tag once it is pushed; tag a new patch version instead.

## Fix an older version

After `1.2` is out, to correct the `1.0` docs:

```bash
git switch -c release/1.0 v1.0.0      # first time only; later: git switch release/1.0
# edit, commit
git tag -a v1.0.1 -m "Fix the auth example"
git push origin release/1.0 v1.0.1
```

If the fix also applies to the current docs, cherry-pick it onto `main`.

## Preview locally

```bash
bash build.sh serve        # one unversioned copy at http://localhost:8000
```

To try the versioned site, publish to your local `gh-pages` branch only and
serve it. Delete that local branch afterwards so it is not pushed by accident.

```bash
bash publish.sh v1.2.0 --no-push   # needs the tag locally
mike serve                         # http://localhost:8000
git branch -D gh-pages
```

## Manage published versions

These change `gh-pages` directly; add `--push` to publish the change.

```bash
mike list                              # versions and aliases
mike retitle 1.0 "1.0 (unsupported)"   # its label in the switcher
mike delete 0.9                        # remove a version
```
