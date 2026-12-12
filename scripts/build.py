"""Build data/*.csv from the Library of Congress MARC 21 bibliographic field list (archive/ecbdlist.html,
https://www.loc.gov/marc/bibliographic/ecbdlist.html). Run: python3 scripts/build.py"""
import csv, html, re

BLOCKS = {"0": "Numbers and codes", "1": "Main entry", "2": "Titles, edition, imprint", "3": "Physical description",
          "4": "Series statements", "5": "Notes", "6": "Subject access", "7": "Added entries and linking entries",
          "8": "Series added entries, holdings, locations", "9": "Local"}

text = html.unescape(re.sub(r"<[^>]+>", "", open("archive/ecbdlist.html", encoding="utf-8", errors="replace").read()))
FIELD = re.compile(r"^(\d{3}) - (.+?)\s*(?:\((NR|R)\))?\s*(?:- )?(?:\[(OBSOLETE|LOCAL|US-LOCAL)\])?\s*$")
STATUS = {None: "current", "OBSOLETE": "obsolete", "LOCAL": "local", "US-LOCAL": "US local"}
SUB = re.compile(r"^\s+\$(\S) - (.+?)(?: \((NR|R)\))?\s*(?:\(([A-Z ]+)\))?\s*(\[OBSOLETE\])?\s*$")
IND = re.compile(r"^\s+(First|Second) - (.+?)\s*(\[OBSOLETE\])?\s*$")
VAL = re.compile(r"^\s+(\S+) - (.+?)\s*(\[OBSOLETE\])?\s*$")

fields, subfields, indicators = [], [], []
cur = section = ind = None
for line in text.splitlines():
    m = FIELD.match(line)
    if m:
        tag = m.group(1)
        name = re.sub(r"\s*\((?:[A-Z]{2} ?)+\)\s*$", "", m.group(2).strip())  # drop format-of-material codes such as (VM)
        cur = {"tag": tag, "name": name, "repeatable": {"R": "true", "NR": "false"}.get(m.group(3) or "", ""),
               "status": STATUS[m.group(4)], "block": f"{tag[0]}XX", "block_name": BLOCKS[tag[0]]}
        fields.append(cur)
        section = ind = None
        continue
    if cur is None:
        continue
    s = line.strip()
    if s.startswith("Indicators"):
        section = "ind"; continue
    if s.startswith("Subfield Codes"):
        section = "sub"; continue
    if s.startswith("Character Positions") or s.startswith("--"):
        section = None; continue
    if section == "sub" and (m := SUB.match(line)):
        subfields.append({"tag": cur["tag"], "field_name": cur["name"], "code": m.group(1), "name": m.group(2).strip(),
                          "repeatable": {"R": "true", "NR": "false"}.get(m.group(3) or "", ""),
                          "obsolete": str(bool(m.group(5))).lower()})
    elif section == "ind" and (m := IND.match(line)):
        ind = {"position": m.group(1).lower(), "meaning": m.group(2).strip()}
    elif section == "ind" and ind and (m := VAL.match(line)):
        indicators.append({"tag": cur["tag"], "field_name": cur["name"], "position": ind["position"], "indicator_meaning": ind["meaning"],
                           "value": m.group(1), "value_meaning": m.group(2).strip(), "obsolete": str(bool(m.group(3))).lower()})

def write(name, rows):
    with open(f"data/{name}.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

# The source lists some codes twice in a field (redefined or reused); number each row within its field.
for rows in (subfields, indicators):
    seq = {}
    for r in rows:
        k = (r["tag"], r["field_name"])
        seq[k] = seq.get(k, 0) + 1
        r["sequence"] = seq[k]
for f in fields:
    f["subfields"] = sum(1 for s in subfields if (s["tag"], s["field_name"]) == (f["tag"], f["name"]))
write("fields", fields)
write("blocks", [{"block": f"{b}XX", "block_label": f"{b}XX {BLOCKS[b]}",
                  "current_fields": sum(f["block"] == f"{b}XX" and f["status"] == "current" for f in fields),
                  "obsolete_fields": sum(f["block"] == f"{b}XX" and f["status"] == "obsolete" for f in fields)}
                 for b in "0123456789" if any(f["block"] == f"{b}XX" for f in fields)])
write("subfields", subfields)
write("indicators", indicators)
print(len(fields), "fields,", {k: sum(f["status"] == k for f in fields) for k in STATUS.values()}, len(subfields), "subfields;", len(indicators), "indicator values")
