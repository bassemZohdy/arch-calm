"""Refresh the catalog tables from the standalone CALM requirement schemas."""
import argparse
import json
import re
from pathlib import Path

domains = {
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
}
root = Path(__file__).resolve().parent
controls = root / "controls"


def load_priorities():
    groups = json.loads((root / "priorities.json").read_text())
    if set(groups) != {"P1", "P2", "P3"}:
        raise ValueError("Expected priority groups P1, P2 and P3")
    priorities = {}
    for priority, ids in groups.items():
        for cid in ids:
            if cid in priorities:
                raise ValueError(f"Duplicate priority assignment: {cid}")
            priorities[cid] = priority
    return priorities


def table(folder, priorities):
    columns = ["ID", "Priority", "Control", "Requirement", "Acceptance check", "Acceptance check", "Source"]
    rows = [columns, ["---"] * len(columns)]
    ids = []
    for path in sorted(folder.glob("*.requirement.json")):
        schema = json.loads(path.read_text())
        props = schema["properties"]
        cid = props["control-id"]["const"]
        ids.append(cid)
        evidence = props["evidence"]
        checks = [f"`{key}`: {evidence['properties'][key]['description']}"
                  for key in evidence["required"]]
        if len(checks) != 2 or path.name != f"{cid.lower()}.requirement.json":
            raise ValueError(f"Unexpected catalog row: {path}")
        row = [f"[{cid}]({path.relative_to(root).as_posix()})", priorities[cid],
               props["name"]["const"], props["description"]["const"], *checks]
        links = []
        for reference in schema.get("$comment", "").split("; "):
            if reference:
                label, url = reference.split(": ", 1)
                links.append(f"[{label}]({url})")
        row.append("; ".join(links) or "Original")
        rows.append(row)
    if not ids:
        raise ValueError(f"No controls in {folder}")
    rows[2:] = sorted(rows[2:], key=lambda row: (row[1], row[0]))
    return ids, "\n".join("| " + " | ".join(row) + " |" for row in rows)


def refresh(check=False):
    guide = root / "README.md"
    text = guide.read_text()
    priorities = load_priorities()
    catalog_ids = []
    counts = {}
    for group in ("architecture", "compliance", "performance", "operational"):
        ids, body = table(controls / group, priorities)
        catalog_ids.extend(ids)
        counts[group] = len(ids)
        start = text.index(f"### {group.title()}\n")
        end = text.index("\nFor recovery," if group == "operational" else "\n### ", start)
        text = text[:text.index("| ID |", start)] + body + "\n\n" + text[end+1:]

    index = ["| Subcategory | Folder | Control IDs |", "| --- | --- | --- |"]
    sections = []
    seen = set()
    for slug, title in domains.items():
        ids, body = table(controls / "security" / slug, priorities)
        catalog_ids.extend(ids)
        seen.update(ids)
        anchor = title.lower().replace(" ", "-")
        index.append(f"| [{title}](#{anchor}) | [{slug}](controls/security/{slug}/) | {', '.join(ids)} |")
        sections.append(f"### {title}\n\n{body}")
    if len(seen) != len(list((controls / "security").rglob("*.requirement.json"))):
        raise ValueError("Duplicate or uncategorized security control")
    counts["security"] = len(seen)
    if set(catalog_ids) != set(priorities) or len(catalog_ids) != len(priorities):
        raise ValueError("Priority assignments must match the catalog one-to-one")
    start = text.index("### Security index")
    end = text.index("## Sources and scope", start)
    text = text[:start] + "\n\n".join(["### Security index", "\n".join(index), *sections]) + "\n\n" + text[end:]
    for group, count in counts.items():
        text = re.sub(rf"(?m)^(\| .*?\(controls/{group}/\) .*? )\d+ controls \|$",
                      rf"\g<1>{count} controls |", text)
    if text != guide.read_text():
        if check:
            raise SystemExit("Stale control tables: run python3 expand.py")
        guide.write_text(text)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail on stale tables without writing")
    refresh(check=parser.parse_args().check)
