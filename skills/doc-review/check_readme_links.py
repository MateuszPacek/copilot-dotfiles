#!/usr/bin/env python3
"""Check that README.md files mention repository files only through links.

Reads every file named README.md under ROOT (default: current folder) and
reports:
- a file or folder of the repository that is mentioned as code text
  (`path`) or as a plain path (path/name.md) without a link;
- a relative link whose target does not exist or is outside ROOT;
- a link anchor (#heading) that matches no heading of the target file.

A mention counts as a repository file when it resolves to an existing file
or folder, relative to the README's folder or to any folder above it up to
ROOT. Folders .git, node_modules, .pytest_cache, __pycache__, .venv and venv are skipped.
Mentions outside the repository (~/..., /..., URLs, names with
spaces or wildcards) are skipped. Fenced code blocks are skipped.
Prints one line per error and exits 1 on any error, 0 otherwise.
Rules: skills/doc-review/SKILL.md ("README links").
"""
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$")
HTML_ID = re.compile(r"""<a\s+[^>]*(?:name|id)\s*=\s*["']([^"']+)["']""", re.I)
LINK = re.compile(r"!?\[((?:[^\[\]]|\[[^\]]*\])*)\]\(\s*(<[^>]*>|[^)\s]*)(?:\s+\"[^\"]*\")?\s*\)")
REF_DEF = re.compile(r"^\s{0,3}\[[^\]]+\]:\s*(<[^>]*>|\S+)")
CODE = re.compile(r"(`+)(.+?)\1")
BARE = re.compile(r"(?<![\w/.~$-])((?:\.{1,2}/)*[\w.-]+(?:/[\w.-]+)*\.(?:md|py|sh|json|jsonc|ya?ml|txt|toml))(?![\w/])")
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
SKIP_CHARS = set(" \t*?<>{}[]|$\"'")
SKIP_DIRS = {".git", "node_modules", ".pytest_cache", "__pycache__", ".venv", "venv"}


def slug(text):
    """GitHub heading anchor for heading text."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"<[^>]+>", "", text).replace("`", "")
    text = re.sub(r"[^\w\- ]", "", text.strip().lower())
    return text.replace(" ", "-")


def anchors(path):
    """All heading anchors of a Markdown file, with GitHub duplicate suffixes."""
    seen, result, fenced = {}, set(), False
    for line in path.read_text(encoding="utf-8").splitlines():
        if FENCE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue
        result.update(m.group(1).lower() for m in HTML_ID.finditer(line))
        m = HEADING.match(line)
        if m:
            base = slug(m.group(1))
            count = seen.get(base, 0)
            seen[base] = count + 1
            result.add(base if count == 0 else f"{base}-{count}")
    return result


def inside(path, root):
    try:
        path.resolve().relative_to(root.resolve())
        return True
    except ValueError:
        return False


def check_link(target, readme, root, cache):
    """Return an error message for a link target, or None."""
    target = target.strip("<>")
    if not target or SCHEME.match(target) or target.startswith("//"):
        return None
    path_part, _, anchor = target.partition("#")
    path_part = unquote(path_part)
    if not path_part:
        dest = readme
    elif path_part.startswith("/"):
        dest = root / path_part.lstrip("/")
    else:
        dest = readme.parent / path_part
    if not inside(dest, root):
        return f"link target outside the repository: {target}"
    if not dest.exists():
        return f"link target does not exist: {target}"
    if anchor:
        if dest.is_dir() or dest.suffix.lower() != ".md":
            return f"anchor on a target that is not a Markdown file: {target}"
        key = dest.resolve()
        if key not in cache:
            cache[key] = anchors(dest)
        if unquote(anchor).lower() not in cache[key]:
            return f"anchor matches no heading in {path_part or readme.name}: #{anchor}"
    return None


def resolve_mention(text, readme, root):
    """Return the existing repository path a mention points to, or None."""
    text = text.strip()
    if len(text) < 2 or text in (".", "..") or any(c in SKIP_CHARS for c in text):
        return None
    if text.startswith(("~", "/", "-")) or SCHEME.match(text):
        return None
    folder = readme.parent
    while True:
        candidate = folder / text
        if candidate.exists() and inside(candidate, root):
            return candidate
        if folder.resolve() == root.resolve():
            return None
        folder = folder.parent


def blank(line, spans):
    chars = list(line)
    for start, end in spans:
        chars[start:end] = " " * (end - start)
    return "".join(chars)


def check_readme(readme, root, cache):
    errors, fenced = [], False
    rel = readme.relative_to(root)
    for number, line in enumerate(readme.read_text(encoding="utf-8").splitlines(), 1):
        if FENCE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue

        def report(message):
            errors.append(f"{rel}:{number}: {message}")

        m = REF_DEF.match(line)
        if m:
            message = check_link(m.group(1), readme, root, cache)
            if message:
                report(message)
            continue
        links = list(LINK.finditer(line))
        for link in links:
            message = check_link(link.group(2), readme, root, cache)
            if message:
                report(message)
        rest = blank(line, [link.span() for link in links])
        codes = list(CODE.finditer(rest))
        for code in codes:
            found = resolve_mention(code.group(2), readme, root)
            if found:
                report(f"mentions `{code.group(2).strip()}` without a link; "
                       f"link it: {relative(found, readme)}")
        rest = blank(rest, [code.span() for code in codes])
        for bare in BARE.finditer(rest):
            found = resolve_mention(bare.group(1), readme, root)
            if found:
                report(f"mentions {bare.group(1)} without a link; link it: {relative(found, readme)}")
    return errors


def relative(path, readme):
    result = os.path.relpath(path.resolve(), readme.parent.resolve()).replace(os.sep, "/")
    return result + "/" if path.is_dir() else result


def readmes(root):
    for path in sorted(root.rglob("README.md")):
        if not SKIP_DIRS.intersection(path.relative_to(root).parts):
            yield path


def check(root):
    """Return (number of README files, list of errors)."""
    root = Path(root)
    cache, errors, files = {}, [], list(readmes(root))
    for readme in files:
        errors.extend(check_readme(readme, root, cache))
    return len(files), errors


def main(argv):
    if len(argv) > 2 or (len(argv) == 2 and argv[1] in ("-h", "--help")):
        print("Usage: check_readme_links.py [ROOT]")
        return 2
    root = Path(argv[1] if len(argv) == 2 else ".")
    if not root.is_dir():
        print(f"Not a folder: {root}")
        return 2
    count, errors = check(root)
    for error in errors:
        print(error)
    print(f"{count} README files checked, {len(errors)} errors.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
