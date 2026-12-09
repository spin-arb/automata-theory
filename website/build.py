"""Discover the public library records and build the GitHub Pages site.

Every committed Markdown record under library/ with complete metadata is published
automatically. website/public.toml holds only the established routes that predate
discovery (frozen so that their URLs, labels and version relationships persist),
reviewed outbound links and explicit publication-safety exclusions.
"""
import argparse
import csv
from dataclasses import dataclass, field
from html import escape
import json
from pathlib import Path, PurePosixPath
import posixpath
import re
import shutil
import subprocess
import tomllib
from urllib.parse import quote, urlsplit

from record_math import typeset


SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
STAGE = SITE / "_stage"
DOCS = STAGE / "docs"
GITHUB = "https://github.com/spin-arb/automata-theory"
MANIFEST = tomllib.loads((SITE / "public.toml").read_text())
CONFIG = (ROOT / "zensical.toml").read_text()
SITE_PREFIX = urlsplit(tomllib.loads(CONFIG)["project"]["site_url"]).path
SOURCE_FILE = re.compile(r"(?:library|research)/[a-zA-Z0-9_./-]*[a-zA-Z0-9_/-]")
LINK = re.compile(r"(!?)\[([^\]\n]*)\]\(([^)\s]+)\)")
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
REQUIRED = ("id", "kind", "notation", "standing", "statement", "hypotheses", "sources", "dependencies")
# The library's own record layout: a level-one title, then a list of `- **key:** value` items
# (values in Markdown, sub-items indented beneath), ended by a `---` rule or by the first
# unindented line of the body. Every record in that layout states these five; notation,
# hypotheses and statement may instead be in the body.
BULLETED_REQUIRED = ("id", "kind", "standing", "sources", "dependencies")
BULLETED_TITLE = re.compile(r"\A(# [^\n]+)\n+(?=- \*\*[a-z_]+:\*\*)")
BULLET_KEY = re.compile(r"^- \*\*([a-z_]+):\*\*[ \t]*(.*)$")
RESERVED = {"index", "sources", "catalogue", "assets", "search", "404"}
# Evidence is linked at a pinned GitHub revision, never copied into the deployment.
EVIDENCE_SUFFIXES = {".py", ".tsv", ".txt", ".md", ".json", ".csv", ".sh"}
SECTIONS = {
    "structures": "Structures", "operators": "Operators", "constructions": "Constructions",
    "laws": "Laws", "derivations": "Derivations", "realisations": "Realisations",
}
EXCLUDED = MANIFEST.get("exclude", {})


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


TRACKED = set(git("ls-files", "-z", "library", "research").split("\0")) - {""}
TRACKED_DIRS = {str(parent) for path in TRACKED for parent in PurePosixPath(path).parents}


@dataclass
class Record:
    path: str
    page: str
    title: str
    meta: dict
    body: str
    version: str | None
    slug: str = ""
    established: bool = False
    provenance: dict = field(default_factory=dict)


def checked_path(path, prefix):
    local = PurePosixPath(path)
    if local.parts[:1] != (prefix,) or ".." in local.parts:
        raise ValueError(f"Outside the {prefix} publication boundary: {path}")
    candidate = ROOT / path
    if not candidate.is_file() or candidate.resolve() != candidate:
        raise ValueError(f"Expected a regular repository file: {path}")
    return candidate


def parse_yaml(text):
    """Read the plain YAML subset used by library front matter; reject anything else."""
    meta, lines, i = {}, text.split("\n"), 0
    while i < len(lines):
        line = lines[i]
        i += 1
        if not line.strip():
            continue
        match = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_-]*):(?: +(.*))?", line)
        if not match:
            raise ValueError(f"unsupported front-matter line {line!r}")
        key, value = match[1], (match[2] or "").strip()
        block = []
        while i < len(lines) and (lines[i].startswith((" ", "\t")) or not lines[i].strip()):
            block.append(lines[i])
            i += 1
        while block and not block[-1].strip():
            block.pop()
        if key in meta:
            raise ValueError(f"repeated front-matter key {key}")
        if value in ("|", "|-"):
            indent = min(len(b) - len(b.lstrip()) for b in block if b.strip()) if block else 0
            meta[key] = "\n".join(b[indent:] for b in block)
        elif value == "":
            items = []
            for entry in block:
                item = re.fullmatch(r"\s+- (.*)", entry)
                if not item:
                    raise ValueError(f"unsupported front-matter list entry {entry!r}")
                items.append(unquote_scalar(item[1].strip()))
            meta[key] = items
        elif block or value[0] in "[{>&*!%@`":
            raise ValueError(f"unsupported front-matter value for {key}")
        else:
            meta[key] = unquote_scalar(value)
    return meta


class Markdown(str):
    """A metadata value written in Markdown (the bulleted layout), rendered as Markdown."""


def parse_bullets(text):
    """Read the bulleted metadata list; each value keeps its Markdown and sub-items."""
    meta, key = {}, None
    for line in text.split("\n"):
        item = BULLET_KEY.match(line)
        if item:
            key = item[1]
            if key in meta:
                raise ValueError(f"Repeated metadata key {key}")
            meta[key] = [item[2]]
        elif key and (line.startswith((" ", "\t")) or not line.strip()):
            meta[key].append(line[2:] if line.startswith("  ") else line.lstrip())
        else:
            raise ValueError(f"Unexpected line in the metadata list: {line!r}")
    meta = {k: Markdown("\n".join(v).strip()) for k, v in meta.items()}
    if re.fullmatch(r"`[^`]+`", meta.get("id", "")):
        meta["id"] = meta["id"][1:-1]
    return meta


def unquote_scalar(value):
    if len(value) >= 2 and value[0] == value[-1] == '"':
        return json.loads(value)
    if len(value) >= 2 and value[0] == value[-1] == "'":
        return value[1:-1].replace("''", "'")
    return value


def split_bullets(text):
    """Return (title, metadata list, body) for the bulleted layout, or None."""
    match = BULLETED_TITLE.match(text)
    if not match:
        return None
    lines = text[match.end():].split("\n")
    end = len(lines)
    for i, line in enumerate(lines):
        if re.fullmatch(r"---[ \t]*", line):
            return match[1], "\n".join(lines[:i]).rstrip(), "\n".join(lines[i + 1:])
        if line.strip() and not BULLET_KEY.match(line) and not line.startswith((" ", "\t")):
            end = i
            break
    return match[1], "\n".join(lines[:end]).rstrip(), "\n".join(lines[end:])


def read_metadata(text):
    """Return (metadata, body, required) for the metadata styles in use, or None for a non-record."""
    bulleted = split_bullets(text)
    if bulleted:
        title, metadata, body = bulleted
        return parse_bullets(metadata), (title + "\n\n" + body).strip(), BULLETED_REQUIRED
    match = re.search(r"(?ms)^(?:\+\+\+|```toml)\n(.*?)\n(?:\+\+\+|```)[ \t]*$", text)
    if match:
        return tomllib.loads(match[1]), (text[:match.start()] + text[match.end():]).strip(), REQUIRED
    match = re.match(r"(?s)---\n(.*?)\n---[ \t]*\n", text)
    if match:
        return parse_yaml(match[1]), text[match.end():].strip(), REQUIRED
    return None


def load_record(path):
    """Return a Record, None for a file that is not a record, or a str exclusion reason."""
    text = checked_path(path, "library").read_text()
    try:
        parsed = read_metadata(text)
    except (ValueError, tomllib.TOMLDecodeError) as error:
        return f"metadata cannot be read: {error}"
    if parsed is None:
        return None
    meta, body, required = parsed
    missing = [key for key in required if key not in meta]
    if missing:
        return "missing metadata: " + ", ".join(missing)
    if not isinstance(meta["id"], str) or not meta["id"].strip():
        return "identifier is not a string"
    if re.search(r"<(?:[A-Za-z][A-Za-z0-9]*(?=[\s/>])|!--)", body):
        return "raw HTML requires a publication review"
    title, _, rest = body.partition("\n")
    if not title.startswith("# "):
        return "no level-one title"
    return Record(path, "", title[2:].strip(), meta, rest.lstrip(), None)


def first_added(path):
    """The commit that introduced a file, and the integration number in its subject."""
    lines = git("log", "--diff-filter=A", "--format=%H %ct %s", "--", path).splitlines()
    if not lines:
        return None, None, None
    sha, stamp, subject = lines[-1].split(" ", 2)
    number = re.search(r"\(#(\d+)\)$", subject)
    return sha, int(stamp), int(number[1]) if number else None


def route_slug(path):
    """A durable route from the canonical path: the file stem, prefixed by its folder.

    A folder's README is the folder's own record, so it takes the folder's name.
    """
    parts = PurePosixPath(path).with_suffix("").parts[1:]
    if parts[-1].lower() == "readme" and len(parts) > 2:
        parts = parts[:-1]
    words = [parts[-1]] if len(parts) < 3 or parts[-1] == parts[-2] else [parts[-2], parts[-1]]
    slug = re.sub(r"[^a-z0-9]+", "-", "-".join(words).lower()).strip("-")
    return slug, re.sub(r"[^a-z0-9]+", "-", "-".join(parts).lower()).strip("-")


def plain_label(title):
    """A navigation label from a title: math markup cannot render in navigation."""
    label = re.sub(r"\s*\(\$[^$]*\$\)", "", title)
    label = re.sub(r"\$([^$]*)\$", lambda m: re.sub(r"\\[A-Za-z]+|[{}\\]", "", m[1]), label)
    return re.sub(r"\s+", " ", label).strip()


def read_catalogue():
    discovered, excluded, ignored = {}, {}, []
    for path in sorted(p for p in TRACKED if p.startswith("library/") and p.endswith(".md")):
        if path in EXCLUDED:
            excluded[path] = "publication exception: " + EXCLUDED[path]
            continue
        loaded = load_record(path)
        if loaded is None:
            ignored.append(path)
        elif isinstance(loaded, str):
            excluded[path] = loaded
        else:
            discovered[path] = loaded
    for path in EXCLUDED:
        known = path in excluded or path.startswith("research/") and (
            path in TRACKED or path.rstrip("/") in TRACKED_DIRS)
        if not known:
            raise ValueError(f"Stale publication exception for an absent path: {path}")

    records, canonical, concepts = {}, {}, {}

    def add(record, slug, version):
        record.slug, record.version = slug, version
        record.page = f"{slug}/{version}.md" if version else f"{slug}.md"
        if record.page in {r.page for r in records.values()}:
            raise ValueError(f"Two records share the route {record.page}")
        records[record.path] = record

    # Established routes: frozen so that published URLs and versions persist.
    for entry in MANIFEST["concept"]:
        slug = entry["slug"]
        versions = entry.get("versions", [None])
        if not SLUG.fullmatch(slug) or slug in concepts or slug in RESERVED:
            raise ValueError(f"Invalid or repeated concept route: {slug}")
        family = []
        for path, version in zip(entry["records"], versions, strict=True):
            if path not in discovered:
                raise ValueError(f"Established route {slug} lost its record {path}: {excluded.get(path)}")
            if version and not SLUG.fullmatch(version):
                raise ValueError(f"Invalid version {version}")
            record = discovered.pop(path)
            record.established = True
            if version:
                provenance = MANIFEST["provenance"][version]
                record.provenance = {"label": provenance["label"], "integration": provenance["integration"]}
            add(record, slug, version)
            family.append(record)
        identifier = family[0].meta["id"]
        if len({r.meta["id"] for r in family}) != 1 or canonical.setdefault(identifier, slug) != slug:
            raise ValueError(f"Expected one identifier per concept for {slug}")
        concepts[slug] = {"label": entry["label"], "records": family, "entry": entry,
                          "family_page": len(family) > 1}

    # Every other record is discovered. Earlier records keep a contested route.
    origins = {path: first_added(path) for path in discovered}
    order = sorted(discovered, key=lambda p: (origins[p][1] or float("inf"), p))
    for path in order:
        record = discovered[path]
        sha, _, number = origins[path]
        record.provenance = {"label": path, "integration": number, "commit": sha}
        identifier = record.meta["id"]
        slug, long_slug = route_slug(path)
        if identifier in canonical:
            concept = concepts[canonical[identifier]]
            version = long_slug
            add(record, concept["records"][0].slug, version)
            concept["records"].append(record)
            continue
        taken = set(concepts) | RESERVED
        if slug in taken:
            slug = long_slug
        if slug in taken or not SLUG.fullmatch(slug):
            raise ValueError(f"Cannot derive a distinct route for {path}")
        add(record, slug, None)
        canonical[identifier] = slug
        concepts[slug] = {"label": plain_label(record.title), "records": [record], "entry": {},
                          "family_page": False}
    return records, canonical, concepts, excluded, ignored


RECORDS, CANONICAL, CONCEPTS, EXCLUSIONS, NON_RECORDS = read_catalogue()
EVIDENCE = dict.fromkeys(MANIFEST["evidence"]["files"], "")
EVIDENCE.update(MANIFEST["evidence"].get("sections", {}))
for evidence in EVIDENCE:
    checked_path(evidence, "research")


def is_public_evidence(path):
    return (path in EVIDENCE or (
        path in TRACKED and path.startswith("research/") and PurePosixPath(path).suffix in EVIDENCE_SUFFIXES
        and not any(path == e or path.startswith(e.rstrip("/") + "/") for e in EXCLUDED)
    ))


def is_public_directory(path):
    return path.startswith("research/") and path in TRACKED_DIRS and not any(
        path == e.rstrip("/") or path.startswith(e.rstrip("/") + "/") for e in EXCLUDED)


PINS = {}


def pin(path):
    if path not in PINS:
        PINS[path] = git("log", "-1", "--format=%H", "--", path)
        if not PINS[path]:
            raise ValueError(f"Cannot pin {path}. Commit it before adding a public link.")
    return PINS[path]


def blob(path, fragment=""):
    return f"{GITHUB}/blob/{pin(path)}/{quote(path)}" + (f"#{fragment}" if fragment else "")


def tree(path):
    return f"{GITHUB}/tree/{pin(path)}/{quote(path)}"


def relative(page, destination):
    return posixpath.relpath(destination, posixpath.dirname(page) or ".")


def html_url(destination, fragment=""):
    return SITE_PREFIX + destination.removesuffix(".md") + "/" + (f"#{fragment}" if fragment else "")


def public_target(path, page, fragment=""):
    path = path.rstrip("/")
    if path in RECORDS:
        destination = relative(page, RECORDS[path].page)
    elif is_public_evidence(path):
        return blob(path, EVIDENCE.get(path) or fragment)
    elif is_public_directory(path):
        return tree(path)
    else:
        children = [record for name, record in RECORDS.items() if name.startswith(path + "/")]
        if len(children) != 1:
            return None
        destination = relative(page, children[0].page)
    return destination + (f"#{fragment}" if fragment else "")


def rewrite_links(body, record):
    """Map internal links to public routes; anything unreviewed keeps only its text."""
    def replace(match):
        image, label, raw = match.groups()
        target = urlsplit(raw)
        if not target.path and not target.netloc and not target.scheme:
            return match[0]
        if target.scheme == "https" and raw in MANIFEST.get("external_links", []) and not image:
            return match[0]
        if target.scheme or target.netloc or image:
            return label
        path = posixpath.normpath(posixpath.join(posixpath.dirname(record.path), target.path))
        mapped = public_target(path, record.page, target.fragment)
        return f"[{label}]({mapped})" if mapped else label

    return LINK.sub(replace, body)


INLINE_MATH = re.compile(r"\$\$(.+?)\$\$|\$([^$\n]+?)\$|\\\((.+?)\\\)", re.S)


def metadata_text(value):
    """Escape a metadata string, keeping its TeX for the renderer and its line breaks."""
    result, end = [], 0
    for match in INLINE_MATH.finditer(value):
        result.append(escape(value[end:match.start()]))
        if match[1] is not None:
            result.append(f'<span class="arithmatex">\\[{escape(match[1])}\\]</span>')
        else:
            result.append(f'<span class="arithmatex">\\({escape(match[2] or match[3])}\\)</span>')
        end = match.end()
    result.append(escape(value[end:]))
    return "".join(result)


def format_metadata(value, page):
    def path_link(text):
        target = public_target(text, page)
        if not target:
            return escape(text)
        if not urlsplit(target).scheme:
            location, _, fragment = target.partition("#")
            destination = posixpath.normpath(posixpath.join(posixpath.dirname(page), location))
            target = html_url(destination, fragment)
        return f'<a href="{escape(target)}">{escape(text)}</a>'

    if isinstance(value, list):
        return "<ul>" + "".join(f"<li>{format_metadata(item, page)}</li>" for item in value) + "</ul>"
    if isinstance(value, dict):
        return "<dl>" + "".join(
            f"<dt>{escape(key)}</dt><dd>{format_metadata(item, page)}</dd>" for key, item in value.items()
        ) + "</dl>"
    value = str(value)
    if value in CANONICAL:
        link = html_url(CANONICAL[value] + ".md")
        return f'<a href="{escape(link)}">{escape(value)}</a>'
    result, end = [], 0
    for match in SOURCE_FILE.finditer(value):
        result.extend((metadata_text(value[end:match.start()]), path_link(match[0])))
        end = match.end()
    return ("".join(result) + metadata_text(value[end:])).replace("\n", "<br>\n")


def heading_link(label, page, target):
    return f"[{label}]({relative(page, target)})"


def mentioned_records(record):
    """Library records named by a record's dependencies, other metadata and internal links."""
    def resolve(text):
        found = []
        for match in SOURCE_FILE.finditer(text):
            path = match[0].rstrip("/")
            if path in RECORDS:
                found.append(RECORDS[path].slug)
        key = CANONICAL.get(text.split(" (", 1)[0].strip())
        if key:
            found.append(key)
        return found

    dependencies = record.meta["dependencies"]
    depends = []
    for value in dependencies if isinstance(dependencies, list) else [dependencies]:
        depends.extend(resolve(str(value)))
        for _, _, raw in LINK.findall(str(value)):
            target = urlsplit(raw)
            if not target.scheme and not target.netloc and target.path:
                path = posixpath.normpath(posixpath.join(posixpath.dirname(record.path), target.path))
                if path in RECORDS:
                    depends.append(RECORDS[path].slug)
    mentions = []
    for _, _, raw in LINK.findall(record.body):
        target = urlsplit(raw)
        if target.scheme or target.netloc or not target.path:
            continue
        path = posixpath.normpath(posixpath.join(posixpath.dirname(record.path), target.path))
        if path in RECORDS:
            mentions.append(RECORDS[path].slug)
    return ([s for s in dict.fromkeys(depends) if s != record.slug],
            [s for s in dict.fromkeys(mentions) if s != record.slug])


DEPENDS, MENTIONS, USED_BY = {}, {}, {}
for _record in RECORDS.values():
    DEPENDS[_record.path], MENTIONS[_record.path] = mentioned_records(_record)
    for _slug in DEPENDS[_record.path] + MENTIONS[_record.path]:
        USED_BY.setdefault(_slug, {}).setdefault(_record.slug, None)


def concept_link(page, slug):
    return f"- {heading_link(CONCEPTS[slug]['label'], page, slug + '.md')}\n"


def relations(slug, record):
    concept = CONCEPTS[slug]
    page = record.page if record else f"{slug}.md"
    members = [record] if record else concept["records"]
    links = dict(concept["entry"].get("related", {}))
    for member in members:
        for key in DEPENDS[member.path] + MENTIONS[member.path]:
            if key != slug:
                links.setdefault(key, CONCEPTS[key]["label"])
    used = [key for key in USED_BY.get(slug, {}) if key != slug and key not in links]
    result = "".join(f"- {heading_link(label, page, target + '.md')}\n" for target, label in links.items())
    backlinks = "".join(concept_link(page, key) for key in used)
    return result, backlinks


def review_line(record):
    if record.path in MANIFEST["review"]:
        return MANIFEST["review"][record.path]
    return MANIFEST["review"]["default"] if record.established else None


def evidence_links(record):
    """Public, pinned links to the research files and folders a record names."""
    contexts = [record.path, record.body] + [json.dumps(v, ensure_ascii=False) for v in record.meta.values()]
    named = []
    for context in contexts:
        for match in SOURCE_FILE.finditer(context):
            if match[0].startswith("research/"):
                named.append(match[0].rstrip("/"))
    for _, _, raw in LINK.findall(record.body):
        target = urlsplit(raw)
        if not target.scheme and not target.netloc and target.path:
            path = posixpath.normpath(posixpath.join(posixpath.dirname(record.path), target.path))
            if path.startswith("research/"):
                named.append(path)
    named = list(dict.fromkeys(named))
    folders = {path if path in TRACKED_DIRS else posixpath.dirname(path) for path in named}
    if record.version and record.established:
        folders.update(
            posixpath.dirname(path) for path in EVIDENCE
            if f"/{record.version.removesuffix('-investigation')}/" in path
        )
    links = {}
    for path in EVIDENCE:
        if posixpath.dirname(path) in folders:
            links[path] = blob(path, EVIDENCE[path])
    for path in named:
        if path not in links and is_public_evidence(path):
            links[path] = blob(path, EVIDENCE.get(path, ""))
    for path in sorted(path for path in named if is_public_directory(path)):
        links.setdefault(path + "/", tree(path))
    return links


def provenance_links(record):
    parts = [f"[Library file at its recorded revision]({blob(record.path)})"]
    integration = record.provenance.get("integration")
    if integration:
        parts.append(f"[Integration #{integration}]({GITHUB}/pull/{integration})")
    elif record.provenance.get("commit"):
        parts.append(f"[Introducing commit]({GITHUB}/commit/{record.provenance['commit']})")
    parts.append(heading_link("Sources and standing", record.page, "sources.md"))
    return " · ".join(parts)


def write_record(slug, record):
    labels = {
        "id": "Library identifier", "kind": "Record type", "notation": "Notation",
        "standing": "Standing", "statement": "Statement", "hypotheses": "Hypotheses",
        "sources": "Source locators", "dependencies": "Dependencies", "evidence": "Evidence locators",
    }
    concept = CONCEPTS[slug]
    intro = ""
    if record.version:
        group = heading_link(concept["label"], record.page, f"{slug}.md")
        intro = f"{group} / {record.provenance['label']}\n\n"
    def value_html(value, block="p"):
        if isinstance(value, Markdown):
            text = separate_displays(typeset(normalise_lists(rewrite_links(value, record))))
            return f'<{block} markdown="block">\n\n{text}\n\n</{block}>'
        return f"<{block}>{format_metadata(value, record.page)}</{block}>"

    statement = value_html(record.meta["statement"], "div") if "statement" in record.meta else ""
    standing = record.meta["standing"]
    if isinstance(standing, Markdown):
        standing_html = ('<div class="record-standing" markdown="block">\n\n**Standing** '
                         f"{typeset(rewrite_links(standing, record))}\n\n</div>")
    else:
        standing_html = (f'<p class="record-standing"><strong>Standing</strong> '
                         f"{format_metadata(standing, record.page)}</p>")
    result = [
        f"# {record.title}\n\n{intro}",
        f'<div class="record-statement">\n{statement}\n{standing_html}\n</div>\n\n',
        separate_displays(wrap_tables(normalise_lists(typeset(normalise_tables(normalise_headings(
            rewrite_links(record.body, record))))))).rstrip()
        + "\n\n",
        "## Record details\n\n<dl class=\"record-meta\">\n",
    ]
    for key, value in record.meta.items():
        if key not in {"statement", "standing"}:
            result.append(f"<dt>{escape(labels.get(key, key))}</dt>{value_html(value, 'dd')}\n")
    review = review_line(record)
    if review:
        result.append(f"<dt>Second reading</dt><dd>{escape(review)}</dd>\n")
    result.append("</dl>\n\n" + provenance_links(record) + "\n\n")

    others = [r for r in concept["records"] if r is not record]
    if others:
        result.append("## Other versions of this identifier\n\n")
        result.extend(f"- {heading_link(r.provenance.get('label') or r.title, record.page, r.page)}\n" for r in others)
        result.append("\n")

    witnesses = evidence_links(record)
    if witnesses:
        result.extend(("## Computational realisations and evidence\n\n", "".join(
            f"- [{posixpath.basename(path.rstrip('/')) + ('/' if path.endswith('/') else '')}]({url})\n"
            for path, url in witnesses.items()
        ), "\n"))

    related, backlinks = relations(slug, record)
    if related:
        result.extend(("## Read alongside\n\n", related, "\n"))
    if backlinks:
        result.extend(("## Used by\n\n", backlinks, "\n"))

    path = DOCS / record.page
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(result))


def write_family(slug, concept):
    family = concept["records"]
    page = f"{slug}.md"
    lines = [f"# {concept['label']}\n",
             f"Library identifier **{escape(family[0].meta['id'])}**. Read each version directly.\n"]
    for record in family:
        lines.append(f"## {heading_link(record.provenance['label'], page, record.page)}\n")
        details = []
        if record.provenance.get("integration"):
            number = record.provenance["integration"]
            details.append(f"[Integration #{number}]({GITHUB}/pull/{number})")
        review = review_line(record)
        if review:
            details.append(review)
        if details:
            lines.append(" · ".join(details) + "\n")
    comparisons = concept["entry"].get("comparisons", [])
    if comparisons:
        lines.append("## Comparing the records\n")
        for comparison in comparisons:
            references = " · ".join(
                heading_link(link["label"], page, link["target"]) for link in comparison["links"]
            )
            lines.append(f"**{comparison['label']}**\n\n{references}\n")
    related, backlinks = relations(slug, None)
    if related:
        lines.extend(("## Read alongside\n", related))
    if backlinks:
        lines.extend(("## Used by\n", backlinks))
    (DOCS / page).write_text("\n".join(lines))


def section_of(concept):
    folder = PurePosixPath(concept["records"][0].path).parts[1]
    return SECTIONS.get(folder, folder.replace("-", " ").capitalize())


def section_order():
    order = list(SECTIONS.values())
    found = {section_of(c) for c in CONCEPTS.values()}
    return [s for s in order if s in found] + sorted(found - set(order))


def leading_standing(value):
    text = str(value).strip().split("\n", 1)[0].replace("`", "")
    return re.split(r"\s*[(;:]", text, maxsplit=1)[0].strip() or text


def write_catalogue():
    lines = [
        "# Catalogue\n",
        f"Every public record in the library: {len(RECORDS)} records under {len(CONCEPTS)} routes. "
        "Each record states its own standing, sources and dependencies; the column below shows "
        "the leading term of its standing.\n",
    ]
    for section in section_order():
        lines.append(f"## {section}\n")
        lines.append("| Record | Identifier | Standing |\n|---|---|---|")
        members = sorted(
            (r for c in CONCEPTS.values() if section_of(c) == section for r in c["records"]),
            key=lambda r: (plain_label(r.title).lower(), r.page),
        )
        for record in members:
            label = plain_label(record.title)
            if record.version:
                label += f" ({record.provenance['label']})"
            title = heading_link(label.replace("|", "\\|"), "catalogue.md", record.page)
            identifier = escape(record.meta["id"]).replace("|", "\\|")
            standing = escape(leading_standing(record.meta["standing"])).replace("|", "\\|")
            lines.append(f"| {title} | `{identifier}` | {standing} |")
        lines.append("")
    (DOCS / "catalogue.md").write_text("\n".join(lines))


def normalise_lists(body):
    """Bridge CommonMark's compact and Python Markdown's four-space sublists."""
    marker = re.compile(r"^( *)(?:[-+*]|\d+\.) ")
    lines = []
    in_list = False
    previous_marker = None
    for line in body.splitlines():
        item = marker.match(line)
        if item and len(item[1]) < 4:
            depth = 4 if item[1] else 0
            if not depth:
                in_list = True
            line = " " * depth + line.lstrip()
            if lines and lines[-1] and previous_marker != depth:
                lines.append("")
            previous_marker = depth
        elif line and in_list and 2 <= len(line) - len(line.lstrip()) < 4:
            line = "    " + line.lstrip()
            previous_marker = None
        elif line:
            in_list = False
            previous_marker = None
        lines.append(line)
    return "\n".join(lines)


def normalise_headings(body):
    """CommonMark needs a space after a heading marker; Python Markdown does not."""
    lines, fence = [], None
    for line in body.splitlines():
        marker = re.match(r"^\s{0,3}(```+|~~~+)", line)
        if marker:
            fence = None if fence == marker[1][0] else marker[1][0]
        elif not fence:
            line = re.sub(r"^#(?=[^\s#])", r"\\#", line)
        lines.append(line)
    return "\n".join(lines)


def normalise_tables(body):
    # A compact |name| in a data row is an absolute value or a cardinality.
    def row(match):
        return re.sub(r"(?<!\\)\|([A-Za-z][A-Za-z_0-9]*)\|", r"\\|\1\\|", match[0])

    return re.sub(r"(?m)^\|.*\|$", row, body)


DISPLAY_MARK = re.compile(r"(?<!\\)\$\$")  # `\$$` is an escaped dollar sign closing inline maths


def separate_displays(body):
    """Set a `$$` display that opens a line apart from the text around it, as GitHub shows it.

    Python Markdown otherwise reads a display inside a paragraph as inline maths, which cannot
    break or scroll. The blank lines keep the display's indentation, so it stays in its list item.
    """
    out, fence, display = [], None, False
    for line in body.splitlines():
        marker = re.match(r"^\s*(```+|~~~+)", line)
        if marker and not display:
            fence = None if fence == marker[1][0] else (fence or marker[1][0])
        stripped = line.strip()
        if fence or marker:
            out.append(line)
            continue
        opens = not display and stripped.startswith("$$")
        if opens and out and out[-1].strip():
            out.append("")
        out.append(line)
        count = len(DISPLAY_MARK.findall(line))
        if display or opens:
            display = (display + count) % 2 == 1
            if not display and stripped.endswith("$$"):
                out.append("")
        elif count % 2:
            display = True  # a display opened mid-line is left as it stands
    return "\n".join(out) + "\n"


TABLE_ROW = re.compile(r"^( *)\|")
TABLE_RULE = re.compile(r"^ *\|? *:?-+:? *(?:\| *:?-+:? *)*\|? *$")


def wrap_tables(body):
    """Put each table in a block of its own that scrolls sideways, so a wide one stays in the column."""
    lines, out, fence = body.splitlines(), [], None
    i = 0
    while i < len(lines):
        line = lines[i]
        marker = re.match(r"^\s*(```+|~~~+)", line)
        if marker:
            fence = None if fence == marker[1][0] else (fence or marker[1][0])
        row = None if fence else TABLE_ROW.match(line)
        if row and i + 1 < len(lines) and TABLE_RULE.match(lines[i + 1]):
            indent, end = row[1], i
            while end < len(lines) and (match := TABLE_ROW.match(lines[end])) and match[1] == indent:
                end += 1
            if out and out[-1].strip():
                out.append("")
            out.extend([f'{indent}<div class="table-scroll" markdown="1">', ""] + lines[i:end] + ["", f"{indent}</div>"])
            if end < len(lines) and lines[end].strip():
                out.append("")
            i = end
            continue
        out.append(line)
        i += 1
    return "\n".join(out) + "\n"


def bibliography():
    """Every pinned source in sources/registry.tsv, with its pin and terms of use."""
    with (ROOT / "sources/registry.tsv").open() as file:
        editions = list(csv.DictReader(file, delimiter="\t"))
    sections = []
    for row in editions:
        title = escape(row["title"], quote=False)
        link = f" [Pinned source]({row['url']})" if row["url"].startswith("https://") else ""
        sections.append(
            f"## {title}\n\n"
            f"**Pin** · {escape(row['edition'], quote=False)} ({escape(row['sha256'], quote=False)}), "
            f"retrieved {row['retrieved_utc']}.{link}\n\n"
            f"**Availability** · {escape(row['availability'], quote=False)}; "
            f"{escape(row['redistribution'], quote=False)}. Registry identifier `{row['id']}`.\n"
        )
    return "\n".join(sections)


def assets():
    vendor = DOCS / "assets/vendor"
    katex = SITE / "node_modules/katex"
    serif = SITE / "node_modules/@fontsource-variable/source-serif-4"
    for package in (katex, serif):
        if not package.is_dir():
            raise SystemExit("Install the locked assets with npm ci --prefix website --ignore-scripts.")
    vendor.mkdir()
    for name in ("katex.min.css", "katex.min.js"):
        shutil.copyfile(katex / "dist" / name, vendor / name)
    shutil.copytree(katex / "dist/fonts", vendor / "fonts")
    shutil.copyfile(katex / "LICENSE", vendor / "KaTeX-LICENSE.txt")
    shutil.copyfile(serif / "LICENSE", vendor / "Source-Serif-LICENSE.txt")
    for style in ("normal", "italic"):
        name = f"source-serif-4-latin-wght-{style}.woff2"
        shutil.copyfile(serif / "files" / name, vendor / name)


def navigation():
    nav = [("Automata theory", "index.md"), ("Catalogue", "catalogue.md")]
    for section in section_order():
        members = sorted(
            ((c["label"], f"{slug}.md") for slug, c in CONCEPTS.items() if section_of(c) == section),
            key=lambda item: item[0].lower(),
        )
        nav.append((section, members))
    nav.append(("Sources and standing", "sources.md"))

    def toml(item):
        label, target = item
        if isinstance(target, list):
            return f"{{{json.dumps(label)} = [\n" + ",\n".join("    " + toml(i) for i in target) + "\n  ]}"
        return f"{{{json.dumps(label)} = {json.dumps(target)}}}"

    return ",\n".join("  " + toml(item) for item in nav)


def report():
    """A non-public summary of what was published and what was withheld, and why."""
    return {
        "records": {path: r.page for path, r in sorted(RECORDS.items())},
        "excluded": dict(sorted(EXCLUSIONS.items())),
        "not_records": NON_RECORDS,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generate-only", action="store_true")
    args = parser.parse_args()
    if STAGE.exists():
        shutil.rmtree(STAGE)
    DOCS.mkdir(parents=True)
    shutil.copytree(SITE / "docs/assets", DOCS / "assets")
    shutil.copyfile(SITE / "docs/index.md", DOCS / "index.md")
    (DOCS / "sources.md").write_text((SITE / "docs/sources.md").read_text().replace("{{ editions }}", bibliography()))
    assets()

    for slug, concept in CONCEPTS.items():
        if concept["family_page"]:
            write_family(slug, concept)
        for record in concept["records"]:
            write_record(slug, record)
    write_catalogue()
    config = CONFIG.replace("[project]\n", f"[project]\nnav = [\n{navigation()}\n]\n", 1)
    (STAGE / "zensical.toml").write_text(config)
    (STAGE / "publication.json").write_text(json.dumps(report(), indent=1) + "\n")
    print(f"Discovered {len(RECORDS)} public records under {len(CONCEPTS)} routes; "
          f"{len(EXCLUSIONS)} withheld, {len(NON_RECORDS)} non-record files.")
    for path, reason in sorted(EXCLUSIONS.items()):
        print(f"  withheld {path}: {reason}")
    if not args.generate_only:
        subprocess.run(["zensical", "build", "-f", str(STAGE / "zensical.toml"), "--clean", "--strict"], cwd=ROOT, check=True)
        output = SITE / "_build"
        if output.exists():
            shutil.rmtree(output)
        (STAGE / "public").rename(output)


if __name__ == "__main__":
    main()
