# Source provenance

The registry pins each source. Seed results from the owner's repositories are pinned by git commit
and path: a record cites the commit, the path and any section identifier, and reads the file at
that commit. They are not copied into this repository.

Each further source needs its own registry row recording bibliographic identity, edition or
version, availability and, where the exact bytes are publicly retrievable, a SHA-256 content pin,
before it is relied on as evidence. Fetched copies of pinned bytes live under the ignored
`sources/cache/` and are never committed. If a retrieved file's digest changes, keep the old pin
and register the new version separately. Freely available copies only; no transcription of
copyrighted text.

Pin's *Mathematical Foundations of Automata Theory* is admitted (registry `pin-mfat`); the first
session to retrieve it records its SHA-256 and version in a new row, keeping this one as history.
