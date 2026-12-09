# Public mathematical website

Canonical URL is <https://spin-arb.github.io/automata-theory/>.

## Build and verify

From the repository root, with Node 22 and uv:

```sh
npm ci --prefix website --ignore-scripts
uv run --no-project -p 3.13 --with zensical==0.0.71 python website/build.py
python3 website/tests/check_site.py
uv run --no-project -p 3.13 --with playwright==1.56.0 playwright install chromium
CHROMIUM=bundled uv run --no-project -p 3.13 --with playwright==1.56.0 python website/tests/look.py
```

The browser check also accepts the path to an installed Chromium via
`CHROMIUM`. The deployable output is `website/_build/`. The build reads Git
history to pin outbound links, so use a full checkout. KaTeX and the reading
font are served locally. Legacy Unicode figures and expressions that are not
recognisable mechanically remain text. Records can also use native Arithmatex
with dollar math or escaped parentheses and brackets.

## Publication

Publication is automatic. `build.py` discovers every committed Markdown record
under `library/` in the library's layout (a level-one title, then a list of
`- **key:** value` items ended by a `---` rule or the body's first heading)
stating `id`, `kind`, `standing`, `sources` and `dependencies`; `notation`,
`hypotheses` and `statement` are shown when the list states them. Metadata in
TOML (`+++` or a `toml` fence) or YAML front matter is read too, and then needs
all eight keys. A record carries no raw HTML. Adding or changing a record needs no
website edit. Files without metadata (folder READMEs) are not records; a record
whose metadata is incomplete or unreadable is withheld and the build names the
reason. `_stage/publication.json` lists what was published and withheld.

- **Routes.** A record takes its file name as its route, prefixed by
  its folder when it sits in a record folder of another name; on a collision
  the earlier record keeps the shorter route. Records sharing an identifier
  are versions of one concept. `public.toml` can freeze a route (`[[concept]]`)
  once one is published and must persist; none is frozen yet.
- **Generated pages.** Navigation and the catalogue group records by library
  folder. Each page links its dependencies and the records that use it, the
  other versions of its identifier, the library file at its recorded revision
  and the integration that introduced it.
- **Evidence.** Research files and folders a record names are linked at their
  pinned GitHub revision and never copied into the deployment.
- **Safety boundary.** Only `library/` records and `research/` evidence are
  published or linked; vendored sources never are. Outbound links outside the
  `external_links` allowlist, images and links outside the boundary keep only
  their text. Add a path to `[exclude]` with its reason to withhold a record or
  evidence path for copyright, private material or operational detail. Record
  a second reading in `[review]` against the exact version it covers;
  otherwise a discovered record's own `standing` is the statement of review.

`tests/check_site.py` checks that every record is reachable from the home page,
and listed in the catalogue and in the search index under its identifier. `tests/check_discovery.py`
commits a synthetic record in a temporary clone and checks that it is
published, navigable, catalogued, searchable and backlinked with no website
edit, and that an `[exclude]` entry withholds it. `check_site.py` runs it; without
zensical on the PATH it checks the generated pages rather than the search index.

## Deployment

The workflow builds PRs that touch the site, library or bibliographical
inputs. Successful pushes on master and master dispatches publish the
validated output to `gh-pages`. In **Settings → Pages**, choose **Deploy from
a branch**, **gh-pages**, **/ (root)**, and save. Branch deployment follows the
species-calculus fixes, including the Ubuntu 24.04 runner and independent Pages
activation. The Zensical and KaTeX configuration follows both species-calculus
and knuth-fascicles. No PR previews are pushed to the production branch.
