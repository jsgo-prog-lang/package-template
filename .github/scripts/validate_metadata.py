#!/usr/bin/env python3
"""Validate the [package] section of a jsgo.mod against the JSGo
package metadata specification (ecosystem/METADATA.md, decision
D-65).

Stdlib only — no third-party dependencies — so any CI runner with
Python 3 can execute it. The parsing mirrors the toolchain's
manifest parser (internal/deps/manifest.go): blank lines and `#`
comments are skipped, `[section]` headers select a section, and
`key = value` lines carry one layer of matching quotes. Only the
[package] section is collected; validation is format-only and makes
no claim about a package's quality (ORGANIZATION.md rule 3).

Exit codes: 0 valid, 1 problems found (one message per line),
2 usage error.
"""

import re
import sys

REQUIRED = ("name", "description", "license", "repository")
OPTIONAL = ("keywords",)
FORBIDDEN = (
    "verified",
    "badge",
    "badges",
    "official",
    "category",
    "categories",
    "reviewed",
    "approved",
    "trusted",
)

NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
LICENSE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.+-]*$")
REPO_RE = re.compile(r"^https://github\.com/[A-Za-z0-9-]+/[A-Za-z0-9][A-Za-z0-9.-]*$")
DESCRIPTION_MAX = 200
KEYWORD_MAX = 48


def unquote(s):
    """Strip one layer of matching single or double quotes."""
    if len(s) >= 2 and (
        (s[0] == '"' and s[-1] == '"') or (s[0] == "'" and s[-1] == "'")
    ):
        return s[1:-1]
    return s


def parse_manifest(path):
    """Return (package dict, saw_section, errors) for the [package]
    section of the manifest at path."""
    package = {}
    saw_section = False
    errors = []
    section = ""
    with open(path, encoding="utf-8") as handle:
        for number, raw in enumerate(handle, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("["):
                if not line.endswith("]"):
                    errors.append(
                        "line %d: malformed section header %r" % (number, line)
                    )
                    continue
                section = line[1:-1].strip()
                if section == "package":
                    saw_section = True
                continue
            key, sep, value = line.partition("=")
            if not sep:
                errors.append(
                    "line %d: expected key = value, found %r" % (number, line)
                )
                continue
            if section == "package":
                package[unquote(key.strip())] = unquote(value.strip())
    return package, saw_section, errors


def parse_string_array(value):
    """Parse a TOML-ish array of quoted strings. Returns (items, error)."""
    text = value.strip()
    if not (text.startswith("[") and text.endswith("]")):
        return None, 'expected an array of strings like ["a", "b"]'
    inner = text[1:-1].strip()
    if not inner:
        return [], None
    items = []
    for part in inner.split(","):
        part = part.strip()
        if len(part) < 2 or part[0] not in "\"'" or part[-1] != part[0]:
            return None, "every element must be a quoted string, found %r" % part
        items.append(part[1:-1])
    return items, None


def validate(package, saw_section, parse_errors):
    """Return one message per problem, empty when valid."""
    problems = list(parse_errors)
    if not saw_section:
        problems.append('missing [package] section (see ecosystem/METADATA.md)')
        return problems
    for key in FORBIDDEN:
        if key in package:
            problems.append(
                "forbidden field %r: metadata may not claim status, "
                "review, or categories" % key
            )
    for key in sorted(package):
        if key not in REQUIRED and key not in OPTIONAL and key not in FORBIDDEN:
            problems.append("unknown field %r" % key)
    for key in REQUIRED:
        if key not in package or not package[key]:
            problems.append("missing required field %r" % key)
    name = package.get("name", "")
    if name and not NAME_RE.match(name):
        problems.append(
            "name %r must be lowercase a-z, 0-9, hyphen, starting with "
            "a letter or digit" % name
        )
    description = package.get("description", "")
    if description and len(description) > DESCRIPTION_MAX:
        problems.append(
            "description is %d characters (max %d)"
            % (len(description), DESCRIPTION_MAX)
        )
    license_id = package.get("license", "")
    if license_id and not LICENSE_RE.match(license_id):
        problems.append(
            "license %r must be an SPDX identifier (letters, digits, ., +, -)"
            % license_id
        )
    repository = package.get("repository", "")
    if repository and not REPO_RE.match(repository):
        problems.append(
            "repository %r must be https://github.com/<owner>/<repo>"
            % repository
        )
    if "keywords" in package:
        items, error = parse_string_array(package["keywords"])
        if error:
            problems.append("keywords: %s" % error)
        else:
            for item in items:
                if not item:
                    problems.append("keywords: empty element")
                elif len(item) > KEYWORD_MAX:
                    problems.append(
                        "keyword %r is %d characters (max %d)"
                        % (item, len(item), KEYWORD_MAX)
                    )
    return problems


def main(argv):
    if len(argv) != 2:
        print("usage: validate_metadata.py <jsgo.mod>", file=sys.stderr)
        return 2
    try:
        package, saw_section, errors = parse_manifest(argv[1])
    except OSError as exc:
        print("validate_metadata.py: %s" % exc, file=sys.stderr)
        return 1
    problems = validate(package, saw_section, errors)
    for problem in problems:
        print("jsgo.mod: %s" % problem)
    if problems:
        print(
            "metadata validation failed: %d problem(s) "
            "(ecosystem/METADATA.md)" % len(problems)
        )
        return 1
    print("metadata ok: %s" % package.get("name"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
