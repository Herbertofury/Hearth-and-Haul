# Source Recovery

## Recovery status

The recovered Backpacks 2.0.2.4 source archive has been materialized, inspected, and prepared for Hearth and Haul publication.

## Source package

File:

`Backpacks-2.0.2.4-FINAL-SOURCE.zip`

Size:

`3,197,981 bytes`

Historical SHA-256:

```
d5798b9031fcf69412d1d1c08ce1a0f562b8cdd68465c11b92cd0327549c2052
```

## Clean publication package

A cleaned source bundle was prepared for repository publication review.

Removed from publication bundle:

- generated release output
- local logs
- process identifiers
- runtime artifacts
- dependency caches
- private storage references

Preserved:

- Java source
- resources
- Gradle configuration
- conversion tooling
- QA tooling
- dependency notes

## Inspection findings

Recovered project characteristics:

- Forge 1.20.1 project
- Sophisticated Backpacks integration
- Curios integration
- Bedrock parity tooling
- QA and regression tooling

Historical validation material is treated as evidence, not as newly reproduced testing.

## Publication rule

Private storage identifiers and private links are intentionally not included in public repository documentation.

## Reproduce the source identity check

The source ZIP is currently not a tracked repository file or a public release asset. The historical identity above is the recovery target, not evidence of a newly obtained or compiled source tree. Retrieve the exact archive from the owner's authorized recovery storage before implementation; do not substitute a similarly named build.

Run the read-only auditor against the exact recovered source archive:

```console
python tools/verify_recovered_source.py "path/to/Backpacks-2.0.2.4-FINAL-SOURCE.zip"
python -m unittest discover -s tests -p "test_*.py" -v
```

The first command requires the exact 3,197,981-byte source ZIP and pinned SHA-256, as a regular file rather than a named pipe, special file, or symbolic link. It verifies every member without extracting or executing anything, refuses inconsistent or unsafe member identities, and lists Java/Gradle/resource and potential notice entries. Keep its report privately until paths and notices are reviewed. A successful audit is only an archive identity/member receipt: it does not certify a reproducible build, licensing for public redistribution, retained creature variants, native gameplay, or an installable release. The unit suite uses synthetic ZIPs and never needs the historical source.

Next acceptance in [issue #1](https://github.com/Herbertofury/Hearth-and-Haul/issues/1): once the correct source and notices are available, compare audited source files with the prepared clean publication bundle; reproduce the exact Forge/Java build from an isolated approved checkout, retain `sqst_bkpk` registry/save identity, then exercise Warden/Bee/Creaking and storage ownership/persistence before promotion.
