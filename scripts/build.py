"""Build data/*.csv from the Library of Congress MARC 21 bibliographic field list (archive/ecbdlist.html,
https://www.loc.gov/marc/bibliographic/ecbdlist.html). Run: python3 scripts/build.py"""
import csv, html, re

BLOCKS = {"0": "Numbers and codes", "1": "Main entry", "2": "Titles, edition, imprint", "3": "Physical description",
          "4": "Series statements", "5": "Notes", "6": "Subject access", "7": "Added entries and linking entries",
          "8": "Series added entries, holdings, locations", "9": "Local"}

text = html.unescape(re.sub(r"<[^>]+>", "", open("archive/ecbdlist.html", encoding="utf-8", errors="replace").read()))
TRAIL = re.compile(r"\s*(\[[A-Z][A-Za-z/ -]*\]|\((?:NR|R)\)|\((?:(?:AM|BK|CF|MP|MU|MX|SE|VM) ?)+\))\s*-?\s*$")  # format-of-material codes

def split_tail(text):
    """Strip trailing markers ([OBSOLETE], (R), (NR), material codes such as (BK VM)) from a name."""
    tokens = []
    while (m := TRAIL.search(text)) and m.start() > 0:
        tokens.append(m.group(1))
        text = text[:m.start()].rstrip(" -")
    rep = "true" if "(R)" in tokens else "false" if "(NR)" in tokens else ""
    status = next((t.strip("[]") for t in tokens if t in ("[OBSOLETE]", "[LOCAL]", "[US-LOCAL]")), None)
    return text.strip(), rep, status

FIELD = re.compile(r"^(\d{3}) - (.+)$")
SUB = re.compile(r"^\s+\$(\S|[a-z0-9]-[a-z0-9])(?: - | )(.+)$")
IND = re.compile(r"^\s+(First|Second) - (.+)$")
VAL = re.compile(r"^\s+(\S+) - (.+)$")
STATUS = {None: "current", "OBSOLETE": "obsolete", "LOCAL": "local", "US-LOCAL": "US local"}

fields, subfields, indicators = [], [], []
cur = section = ind = None
for line in text.splitlines():
    m = FIELD.match(line)
    if m:
        tag = m.group(1)
        name, rep, status = split_tail(m.group(2))
        cur = {"tag": tag, "name": name, "repeatable": rep, "status": STATUS[status],
               "block": f"{tag[0]}XX", "block_name": BLOCKS[tag[0]]}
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
        name, rep, status = split_tail(m.group(2))
        subfields.append({"tag": cur["tag"], "field_name": cur["name"], "code": m.group(1), "name": name,
                          "repeatable": rep, "obsolete": str(status == "OBSOLETE").lower()})
    elif section == "ind" and (m := IND.match(line)):
        meaning, _, status = split_tail(m.group(2))
        ind = {"position": m.group(1).lower(), "meaning": meaning, "obsolete": status == "OBSOLETE"}
    elif section == "ind" and ind and (m := VAL.match(line)):
        indicators.append({"tag": cur["tag"], "field_name": cur["name"], "position": ind["position"], "indicator_meaning": ind["meaning"],
                           "value": m.group(1), "value_meaning": split_tail(m.group(2))[0],
                           "obsolete": str(split_tail(m.group(2))[2] == "OBSOLETE" or ind["obsolete"]).lower()})  # a value under an obsolete indicator is obsolete too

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
