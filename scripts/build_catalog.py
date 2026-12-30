"""Refresh the generated catalog tables and counts from the CALM schemas."""
import argparse
import json
import re
from pathlib import Path

DOMAINS = {
    "identity-access": "Identity and access",
    "capability-governance": "Capabilities and transactions",
    "data-protection": "Data and secrets",
    "communications": "Communications and provider boundaries",
    "model-safety": "Model inputs and outputs",
    "knowledge-memory": "Retrieval and persistent memory",
    "execution-safety": "Execution limits and isolation",
    "monitoring-response": "Monitoring and incident response",
    "release-assurance": "Release and supply chain assurance",
    "availability-recovery": "Availability and recovery",
    "platform-protection": "Platform access and isolation",
    "application-assurance": "Application and vulnerability assurance",
}
GROUPS = ("architecture", "compliance", "performance", "operational")
ROOT = Path(__file__).resolve().parent.parent
CONTROLS = ROOT / "controls"


def load_priorities():
    groups = json.loads((ROOT / "priorities.json").read_text())
    if set(groups) != {"P1", "P2", "P3"}:
        raise ValueError("Expected priority groups P1, P2 and P3")
    priorities = {}
    for priority, ids in groups.items():
        for cid in ids:
            if cid in priorities:
                raise ValueError(f"Duplicate priority assignment: {cid}")
            priorities[cid] = priority
    return priorities


def render(rows):
    return "\n".join("| " + " | ".join(row) + " |" for row in rows)


def sources(comment):
    links = [reference.split(": ", 1) for reference in comment.split("; ") if reference]
    return "; ".join(f"[{label}]({url})" for label, url in links) or "Original"


def table(folder, priorities):
    rows = []
    for path in sorted(folder.glob("*.requirement.json")):
        schema = json.loads(path.read_text())
        props = schema["properties"]
        cid = props["control-id"]["const"]
        evidence = props["evidence"]
        checks = [f"`{key}`: {evidence['properties'][key]['description']}"
                  for key in evidence["required"]]
        if len(checks) != 2 or path.name != f"{cid.lower()}.requirement.json":
            raise ValueError(f"Unexpected catalog row: {path}")
        if cid not in priorities:
            raise ValueError(f"No priority assigned: {cid}")
        rows.append([f"[{cid}]({path.relative_to(CONTROLS).as_posix()})", priorities[cid],
                     props["name"]["const"], props["description"]["const"], *checks,
                     sources(schema.get("$comment", ""))])
    if not rows:
        raise ValueError(f"No controls in {folder}")
    ids = [row[0][1:row[0].index("]")] for row in rows]
    columns = ["ID", "Priority", "Control", "Requirement", "First check", "Second check", "Source"]
    rows.sort(key=lambda row: (row[1], row[0]))
    return ids, render([columns, ["---"] * len(columns), *rows])


def replace_block(text, name, body):
    start, end = f"<!-- generated:{name} -->\n", f"<!-- /generated:{name} -->"
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"Expected one generated block: {name}")
    head, rest = text.split(start)
    return head + start + body + "\n" + end + rest.split(end)[1]


def substitute(pattern, replacement, text):
    text, count = re.subn(pattern, replacement, text)
    if not count:
        raise ValueError(f"No count to update: {pattern}")
    return text


def build():
    """Return the expected content of every document that has generated parts."""
    priorities = load_priorities()
    guide = (CONTROLS / "README.md").read_text()
    counts, catalog_ids = {}, []
    for group in GROUPS:
        ids, body = table(CONTROLS / group, priorities)
        catalog_ids += ids
        counts[group] = len(ids)
        guide = replace_block(guide, group, body)

    index = [["Subcategory", "Folder", "Control IDs"], ["---"] * 3]
    sections, security_ids = [], []
    for slug, title in DOMAINS.items():
        ids, body = table(CONTROLS / "security" / slug, priorities)
        security_ids += ids
        anchor = title.lower().replace(" ", "-")
        index.append([f"[{title}](#{anchor})", f"[{slug}](security/{slug}/)", ", ".join(ids)])
        sections.append(f"### {title}\n\n{body}")
    counts["security"] = len(security_ids)
    guide = replace_block(guide, "security",
                          "\n\n".join(["### Security index", render(index), *sections]))

    catalog_ids += security_ids
    if len(catalog_ids) != len(list(CONTROLS.rglob("*.requirement.json"))):
        raise ValueError("Duplicate or uncategorized control")
    if sorted(catalog_ids) != sorted(priorities):
        raise ValueError("Priority assignments must match the catalog one-to-one")
    for group, count in counts.items():
        guide = substitute(rf"(?m)^(\| [^|]*\]\({group}/\) .*? )\d+ controls \|$",
                           rf"\g<1>{count} controls |", guide)

    front = (ROOT / "README.md").read_text()
    components = len(list((ROOT / "standards").glob("*/*.standard.json")))
    decorators = len(list((ROOT / "standards/decorators").rglob("*.standard.json")))
    patterns = len(list((ROOT / "patterns").rglob("*.pattern.json")))
    examples = len(list((ROOT / "decorators").rglob("*.decorator.json")))
    manifest = json.loads((ROOT / "package.json").read_text())
    cli = manifest["devDependencies"]["@finos/calm-cli"]
    for expression, replacement in (
        (r"\[\d+ patterns\]", f"[{patterns} patterns]"),
        (r"\[\d+ standards\]", f"[{components + decorators} standards]"),
        (r"\d+ component contracts and \d+ decorator",
         f"{components} component contracts and {decorators} decorator"),
        (r"\[\d+ controls\]", f"[{len(catalog_ids)} controls]"),
        (r"\[\d+ decorator examples\]", f"[{examples} decorator examples]"),
        (r"calm-common-\d+\.\d+\.\d+\.tgz", f"{manifest['name']}-{manifest['version']}.tgz"),
        (r"@finos/calm-cli@[\d.]+", f"@finos/calm-cli@{cli}"),
    ):
        front = substitute(expression, replacement, front)
    return {CONTROLS / "README.md": guide, ROOT / "README.md": front}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail on stale content without writing")
    check = parser.parse_args().check
    stale = {path: text for path, text in build().items() if text != path.read_text()}
    if check and stale:
        names = ", ".join(str(path.relative_to(ROOT)) for path in stale)
        raise SystemExit(f"Stale catalog content in {names}: run npm run build")
    for path, text in stale.items():
        path.write_text(text)


if __name__ == "__main__":
    main()
