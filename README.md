# greet

A friendly greeting for JSGo programs — the standard **package
template** for `github.com/jsgo-prog-lang`. No badges, no claims: the
metadata below is the whole story.

## Install

```bash
jsgo get github.com/jsgo-prog-lang/package-template@^1.0
```

```jsgo
import * as pkg from "github.com/jsgo-prog-lang/package-template";

function main() {
    println(pkg.greet("world")); // hello, world
}
```

The star form binds any explicit namespace; `{ greet } from "…"` binds
the function directly. The plain form (`import "github.com/…";`) binds
the repository's last path segment as a call namespace — and reports
`E0108` with the star-form help when that segment is not a valid
identifier, as this template's hyphenated name is not
(`docs/FEATURE_STATUS.md`, package imports).

## Develop

```bash
jsgo check          # parse and type-check
jsgo fmt            # rewrite to the house style (idempotent)
jsgo lint --strict  # soundness warnings as failures
jsgo test           # run Test* functions under tests/
jsgo doc            # regenerate doc/API.md (kept current in CI)
```

## Creating a package from this template

1. Copy this repository (or use it as a GitHub template).
2. Rename: `module` in `jsgo.mod`, the `src/greet.jsgo` file, and
   every `greet` reference below.
3. Fill in the `[package]` metadata — `name`, `description`,
   `license`, `repository`, optional `keywords`
   ([the metadata spec](https://github.com/jsgo-prog-lang/jsgo-docs/blob/main/METADATA.md)).
4. Update the `LICENSE` copyright line.
5. Tag `v1.0.0` (semver) when ready; users install from the tag.

## Layout

```
jsgo.mod          module, build, [package] metadata, dependencies
src/greet.jsgo    the library (no main needed)
tests/            Test* functions, run with `jsgo test`
doc/API.md        generated API reference (`jsgo doc`)
.github/          CI: fmt, check, lint, test, doc, metadata, license, secrets
```

## License

MIT — see [`LICENSE`](LICENSE).
