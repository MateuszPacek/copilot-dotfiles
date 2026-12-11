#!/usr/bin/env python3
"""Check the BR, KPI, PRD and TR folder trees: file names, IDs, interface placement, parents, BR-KPI links, value references and open placeholders.

Reads docs/requirements/br/, kpi/, prd/ and tr/ under ROOT (default: the
current folder). Prints one line per error and exits 1 on any error, 0 otherwise.
Rules: skills/requirements-authoring/SKILL.md, sections "Folder tree and IDs",
"Feature-based PRD tree" and "Values file". The values file is optional. The PRD tree may use the path-based scheme, the
feature-based scheme, or both during a conversion.
"""
import re
import sys
from pathlib import Path

LAYERS = {"br": "BR", "kpi": "KPI", "prd": "PRD", "tr": "TR"}
NAME = re.compile(r"^(\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*$")
PLAIN_NAME = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")
RULES_FOLDER = re.compile(r"^\d{2}-rules$")
HEAD = re.compile(r"^## (.*)$", re.M)
TITLE = re.compile(r"^# (.*)$", re.M)
REQ_HEAD = re.compile(r"^((?:BR|KPI|PRD|TR)(?:-\d{2})+-\d{3})\b")
NEW_REQ_HEAD = re.compile(r"^(PRD-F-\d{4}-\d{3}|PRD-C-\d{2}-\d{2}-\d{3}|PRD-R-\d{4})\b")
DIA_HEAD = re.compile(r"^DIA-\d{3}\b")
FEATURE_ACCEPTANCE = "Feature acceptance"
FIELD = r"^- \*\*{}:\*\*(.*)$"
CODE = re.compile(r"^\d{2}(?:-\d{2})*$")
PLACEHOLDER = re.compile(r"<[A-Za-z][^<>]*>")
OPEN_ITEM = re.compile(r"<[A-Za-z][^<>]*>|\bTBD\b|\bTODO\b|\?\?\?")
OWNER = re.compile(r"\bowner\s*:", re.I)
FIELD_LINE = re.compile(r"^- \*\*([^*]+):\*\*(.*)$", re.M)
VALUES_FILE = "values.md"
IGNORED = {"README.md", VALUES_FILE}
VAL_ID = re.compile(r"^VAL-\d{2}(?:-\d{2})*-\d{3}$")
VAL_ROW = re.compile(r"^\|\s*(VAL-[^|]*?)\s*\|[^|]*\|\s*([^|]*?)\s*\|", re.M)
VAL_REF = re.compile(r"\[(VAL-[^\]:]*):\s*([^\]]*)\]")
VAL_LOOSE = re.compile(r"\bVAL-\d")
PRD_ROOT_IGNORED = {"id-map.md"}
FEATURE_ID = r"PRD-F-\d{4}"
CAPABILITY_ID = r"PRD-C-\d{2}-\d{2}"
RULE_ID = r"PRD-R-\d{4}"
PRD_REQ = r"PRD-(?:F-\d{4}-\d{3}|C-\d{2}-\d{2}-\d{3}|R-\d{4}|\d{2}(?:-\d{2})*-\d{3})"
PARENT_PATTERN = {"PRD": r"BR(?:-\d{2})+-\d{3}", "TR": PRD_REQ}
PARENT_OF = {"PRD": "BR", "TR": "PRD"}
BR_GAP = "BR gap"


def sections(text):
    """Yield (heading, body) for each '## ' section."""
    starts = [m.start() for m in HEAD.finditer(text)] + [len(text)]
    for a, b in zip(starts, starts[1:]):
        body = text[a:b]
        yield body.splitlines()[0][3:].strip(), body


def header(text):
    """Text before the first '## ' section."""
    m = HEAD.search(text)
    return text[: m.start()] if m else text


def field(body, name):
    m = re.search(FIELD.format(re.escape(name)), body, re.M)
    return m.group(1).strip() if m else None


def walk(layer_dir, errors):
    """Return {file: (kind, codes)} and the set of module codes.

    kind is "path" for path-based chapter files. In the PRD tree it can also be
    "capability" (_capability.md), "feature" (unnumbered file in a capability
    folder), "rule" (file in the NN-rules folder) or "variants" (variants.md in
    a product folder).
    """
    files, modules = {}, set()
    is_prd = layer_dir.name == "prd"

    def visit(folder, codes):
        seen = {}
        capability_folder = is_prd and (folder / "_capability.md").is_file()
        rules_folder = is_prd and len(codes) == 1 and RULES_FOLDER.match(folder.name)
        for p in sorted(folder.iterdir()):
            rel = p.relative_to(layer_dir.parent.parent.parent)
            if p.name in IGNORED:
                continue
            if is_prd and not codes and p.name in PRD_ROOT_IGNORED:
                continue
            if p.is_file() and p.name == "_index.md":
                if not codes:
                    errors.append(f"{rel}: no _index.md at the layer root; use 01-general.md")
                else:
                    files[p] = ("path", codes)
                continue
            if p.is_file() and p.name == "_capability.md":
                if not is_prd:
                    errors.append(f"{rel}: _capability.md is allowed only in the PRD tree")
                elif len(codes) != 2:
                    errors.append(f"{rel}: a capability folder sits directly in a product folder (prd/NN-product/NN-capability/)")
                else:
                    files[p] = ("capability", codes)
                continue
            if p.is_file() and p.suffix != ".md":
                errors.append(f"{rel}: only .md files are allowed")
                continue
            stem = p.stem if p.is_file() else p.name
            if is_prd and p.is_file() and stem == "variants" and len(codes) == 1:
                files[p] = ("variants", codes)
                continue
            if is_prd and p.is_file() and (capability_folder or rules_folder) and PLAIN_NAME.match(stem):
                files[p] = ("rule" if rules_folder else "feature", codes)
                continue
            m = NAME.match(stem)
            if not m:
                errors.append(f"{rel}: name must be NN-lowercase-name (two digits, a hyphen, a lowercase name)")
                continue
            num = m.group(1)
            if num == "00":
                errors.append(f"{rel}: number 00 is not allowed")
                continue
            if num in seen:
                errors.append(f"{rel}: number {num} is already used by {seen[num]}")
                continue
            seen[num] = p.name
            if not codes and num == "01" and not (p.is_file() and stem == "01-general"):
                errors.append(f"{rel}: number 01 at the layer root is reserved for 01-general.md")
            mycodes = codes + [num]
            modules.add("-".join(mycodes))
            if p.is_dir():
                visit(p, mycodes)
            else:
                files[p] = ("path", mycodes)

    if layer_dir.is_dir():
        visit(layer_dir, [])
    return files, modules


def lowest_common(codes_list):
    """Codes shared at the start of every code list."""
    parts = [c.split("-") for c in codes_list]
    common = []
    for level in zip(*parts):
        if len(set(level)) != 1:
            break
        common.append(level[0])
    return common


def check_open_items(rel, rid, body, errors):
    """A requirement field must not keep a placeholder (TBD, TODO, ???, <...>) unless the same line names an owner."""
    for m in FIELD_LINE.finditer(body):
        line = re.sub(r"`[^`]*`", "", m.group(0))
        found = OPEN_ITEM.search(line)
        if found and not OWNER.search(line):
            errors.append(f"{rel}: {rid} {m.group(1).strip()} has an open placeholder '{found.group(0)}' without an owner (add 'owner: <name>' on the same line or resolve it)")


def check_kpi_link(prefix, rel, rid, codes, body, ids, bodies, errors):
    """A BR lists its KPIs; a KPI names its BR, sits in the KPI file that mirrors the BR file, and is listed by that BR."""
    if prefix == "BR":
        value = field(body, "KPI")
        if value is None:
            errors.append(f"{rel}: {rid} has no KPI field")
            return
        kids = re.findall(r"KPI(?:-\d{2})+-\d{3}", value)
        if not kids and not PLACEHOLDER.search(value):
            errors.append(f"{rel}: {rid} KPI field names no KPI")
        for kid in kids:
            if kid not in ids["KPI"]:
                errors.append(f"{rel}: {rid} KPI {kid} does not exist")
        return
    value = field(body, "Business requirement")
    if value is None:
        errors.append(f"{rel}: {rid} has no Business requirement field")
        return
    bids = re.findall(r"BR(?:-\d{2})+-\d{3}", value)
    if not bids:
        errors.append(f"{rel}: {rid} Business requirement must name a BR")
    for bid in bids:
        if bid not in ids["BR"]:
            errors.append(f"{rel}: {rid} Business requirement {bid} does not exist")
            continue
        bcodes, bbody = bodies[bid]
        if bcodes != codes:
            errors.append(f"{rel}: {rid} belongs in the KPI file that mirrors {bid} (IDs KPI-{'-'.join(bcodes)}-NNN)")
        if rid not in (field(bbody, "KPI") or ""):
            errors.append(f"{rel}: {rid} is not listed in the KPI field of {bid}")


def check_path_file(f, rel, prefix, codes, text, ids, bodies, parsed, modules, errors):
    expected = f"{prefix}-{'-'.join(codes)}-"
    for heading, body in sections(text):
        if DIA_HEAD.match(heading):
            continue
        m = REQ_HEAD.match(heading)
        if not m:
            errors.append(f"{rel}: heading '## {heading}' is not a requirement ID ({expected}NNN) or a diagram ID (DIA-NNN)")
            continue
        rid = m.group(1)
        if not rid.startswith(expected) or len(rid) != len(expected) + 3:
            errors.append(f"{rel}: {rid} does not match its location; IDs in this file are {expected}NNN")
            continue
        if rid in ids[prefix]:
            errors.append(f"{rel}: {rid} is defined twice")
            continue
        ids[prefix].add(rid)
        bodies[rid] = (codes, body)
        parsed[prefix].append((rel, rid, codes, body, modules, True))


def check_feature_file(f, rel, kind, codes, text, ids, parsed, prd, errors):
    """Capability, feature and rule files of the feature-based PRD tree."""
    title = TITLE.search(header(text))
    title = title.group(1).strip() if title else ""
    if kind == "capability":
        own = f"PRD-C-{'-'.join(codes)}"
        if not re.match(rf"^{re.escape(own)}\b", title):
            errors.append(f"{rel}: title must start with {own} (the capability ID follows the folder numbers)")
            return
        if own in prd["capabilities"]:
            errors.append(f"{rel}: {own} is defined twice")
            return
        prd["capabilities"][own] = (rel, header(text))
        allowed = rf"^({re.escape(own)}-\d{{3}})\b"
        expect = f"{own}-NNN"
    elif kind == "feature":
        m = re.match(rf"^({FEATURE_ID})\b", title)
        if not m:
            errors.append(f"{rel}: title must start with a feature ID (PRD-F-NNNN)")
            return
        own = m.group(1)
        if own in prd["features"]:
            errors.append(f"{rel}: {own} is defined twice (also in {prd['features'][own][0]})")
            return
        prd["features"][own] = (rel, header(text), f"PRD-C-{'-'.join(codes)}")
        allowed = rf"^({re.escape(own)}-\d{{3}})\b"
        expect = f"{own}-NNN"
    else:
        own = None
        allowed = rf"^({RULE_ID})\b"
        expect = "PRD-R-NNNN"
    for heading, body in sections(text):
        if DIA_HEAD.match(heading) or (kind == "feature" and heading == FEATURE_ACCEPTANCE):
            continue
        m = re.match(allowed, heading)
        if not m:
            errors.append(f"{rel}: heading '## {heading}' is not a requirement ID ({expect}) or a diagram ID (DIA-NNN)")
            continue
        rid = m.group(1)
        if rid in ids["PRD"]:
            errors.append(f"{rel}: {rid} is defined twice")
            continue
        ids["PRD"].add(rid)
        parsed["PRD"].append((rel, rid, codes, body, set(), False))


def check_feature_links(ids, prd, root, errors):
    """Capabilities and features list each other; links name existing IDs; every feature is in the register."""
    for cid, (rel, head) in prd["capabilities"].items():
        listed = re.findall(FEATURE_ID, field(head, "Features") or "")
        for fid in listed:
            if fid not in prd["features"]:
                errors.append(f"{rel}: {cid} Features names {fid}, which does not exist")
            elif cid not in (field(prd["features"][fid][1], "Capabilities") or ""):
                errors.append(f"{rel}: {cid} lists {fid}, but {fid} does not name {cid} in Capabilities")
    register = root / "docs" / "requirements" / "prd" / "README.md"
    register_text = register.read_text(encoding="utf-8") if register.is_file() else ""
    for fid, (rel, head, home) in prd["features"].items():
        value = field(head, "Capabilities")
        if value is None:
            errors.append(f"{rel}: {fid} has no Capabilities field")
            continue
        cids = re.findall(CAPABILITY_ID, value)
        if home not in cids:
            errors.append(f"{rel}: {fid} sits in {home} but does not name it in Capabilities")
        for cid in cids:
            if cid not in prd["capabilities"]:
                errors.append(f"{rel}: {fid} Capabilities names {cid}, which does not exist")
            elif fid not in (field(prd["capabilities"][cid][1], "Features") or ""):
                errors.append(f"{rel}: {fid} names {cid}, but {cid} does not list {fid} in Features")
        for name, pattern in (
            ("Depends on", rf"{PRD_REQ}|{FEATURE_ID}"),
            ("Uses", PRD_REQ),
            ("Composed of", FEATURE_ID),
            ("Rules", RULE_ID),
        ):
            for ref in re.findall(pattern, field(head, name) or ""):
                if ref not in prd["features"] and ref not in ids["PRD"]:
                    errors.append(f"{rel}: {fid} {name} names {ref}, which does not exist")
        if fid not in register_text:
            errors.append(f"{rel}: {fid} is not listed in the feature register prd/README.md")
    for rel, body in prd["variants"]:
        for fid in set(re.findall(rf"{FEATURE_ID}(?!-\d)", body)):
            if fid not in prd["features"]:
                errors.append(f"{rel}: names {fid}, which does not exist")


def check_values(req_dir, root, errors):
    """Every [VAL-ID: value] in the BR and KPI trees names a value of kpi/values.md and repeats it exactly; every value is used."""
    vfile = req_dir / "kpi" / VALUES_FILE
    refs = []
    for folder in ("br", "kpi"):
        base = req_dir / folder
        if not base.is_dir():
            continue
        for f in sorted(base.rglob("*.md")):
            if f.name in IGNORED:
                continue
            text = re.sub(r"`[^`]*`", "", f.read_text(encoding="utf-8"))
            rel = f.relative_to(root)
            found = list(VAL_REF.finditer(text))
            for m in found:
                refs.append((rel, m.group(1).strip(), m.group(2).strip()))
            if len(VAL_LOOSE.findall(text)) != len(found):
                errors.append(f"{rel}: a value is referenced without the form [VAL-ID: value]")
    if not vfile.is_file():
        if refs:
            errors.append(f"{refs[0][0]}: references values, but {vfile.relative_to(root)} does not exist")
        return None
    values = {}
    for m in VAL_ROW.finditer(vfile.read_text(encoding="utf-8")):
        vid, val = m.group(1).strip(), m.group(2).strip()
        rel = vfile.relative_to(root)
        if not VAL_ID.match(vid):
            errors.append(f"{rel}: {vid} is not a value ID (VAL-NN-...-NNN)")
        elif vid in values:
            errors.append(f"{rel}: {vid} is defined twice")
        else:
            values[vid] = val
    used = set()
    for rel, vid, val in refs:
        if vid not in values:
            errors.append(f"{rel}: value {vid} does not exist in {VALUES_FILE}")
            continue
        used.add(vid)
        if val != values[vid]:
            errors.append(f"{rel}: [{vid}: {val}] does not match the value in {VALUES_FILE} ({values[vid]})")
    for vid in sorted(set(values) - used):
        errors.append(f"{vfile.relative_to(root)}: {vid} is not used by any BR or KPI")
    return len(values)


def check(root):
    root = Path(root)
    req_dir = root / "docs" / "requirements"
    errors, ids = [], {}
    parsed, bodies = {}, {}
    prd = {"capabilities": {}, "features": {}, "variants": []}
    for folder, prefix in LAYERS.items():
        files, modules = walk(req_dir / folder, errors)
        ids[prefix] = set()
        parsed[prefix] = []
        for f, (kind, codes) in files.items():
            rel = f.relative_to(root)
            text = f.read_text(encoding="utf-8")
            if kind == "path":
                check_path_file(f, rel, prefix, codes, text, ids, bodies, parsed, modules, errors)
            elif kind == "variants":
                prd["variants"].append((rel, text))
            else:
                check_feature_file(f, rel, kind, codes, text, ids, parsed, prd, errors)
    for prefix in LAYERS.values():
        for rel, rid, codes, body, modules, _ in parsed[prefix]:
            check_open_items(rel, rid, body, errors)
    for prefix in ("BR", "KPI"):
        for rel, rid, codes, body, modules, _ in parsed[prefix]:
            check_kpi_link(prefix, rel, rid, codes, body, ids, bodies, errors)
    for prefix in ("PRD", "TR"):
        for rel, rid, codes, body, modules, path_based in parsed[prefix]:
            connects = field(body, "Connects")
            if path_based and connects and not PLACEHOLDER.search(connects):
                targets = [c.strip() for c in connects.split(",") if c.strip()]
                bad = [c for c in targets if not CODE.match(c) or c not in modules]
                if bad:
                    errors.append(f"{rel}: {rid} Connects names modules that do not exist: {', '.join(bad)}")
                elif len(set(targets)) < 2:
                    errors.append(f"{rel}: {rid} Connects must name at least two different modules")
                else:
                    home = lowest_common(targets) or ["01"]
                    if home != codes:
                        place = f"{prefix}-{'-'.join(home)}-NNN"
                        errors.append(f"{rel}: {rid} is an interface between {', '.join(targets)} and belongs in the chapter with IDs {place}")
            parent = field(body, "Parent")
            want = PARENT_OF[prefix]
            if parent is None:
                errors.append(f"{rel}: {rid} has no Parent field")
            elif not PLACEHOLDER.search(parent) and not (prefix == "PRD" and BR_GAP in parent):
                pids = re.findall(PARENT_PATTERN[prefix], parent)
                if not pids:
                    errors.append(f"{rel}: {rid} Parent must name a {want} requirement")
                for pid in pids:
                    if pid not in ids[want]:
                        errors.append(f"{rel}: {rid} Parent {pid} does not exist")
            for ref in re.findall(PRD_REQ, field(body, "Uses") or ""):
                if ref not in ids["PRD"]:
                    errors.append(f"{rel}: {rid} Uses {ref}, which does not exist")
    check_feature_links(ids, prd, root, errors)
    counts = {k: len(v) for k, v in ids.items()}
    values = check_values(req_dir, root, errors)
    if values is not None:
        counts["VAL"] = values
    return errors, counts


def main():
    errors, counts = check(sys.argv[1] if len(sys.argv) > 1 else ".")
    for e in errors:
        print(f"FAIL {e}")
    summary = ", ".join(f"{n} {k}" for k, n in counts.items())
    print(f"{'FAIL' if errors else 'PASS'}: {summary} requirement(s), {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
