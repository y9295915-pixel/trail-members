"""Add direct OpenStreetMap route nodes to an existing GPX 1.1 file."""
import argparse
import re
from decimal import Decimal
from pathlib import Path

from lxml import etree as xml

G = "{http://www.topografix.com/GPX/1/1}"
OSM = "https://www.openstreetmap.org/node/"


def read(path):
    doc = xml.parse(str(path.resolve()), xml.XMLParser(resolve_entities=False, no_network=True))
    if doc.docinfo.doctype:
        raise ValueError("DOCTYPE is unsupported")
    return doc


def coords(node):
    lat, lon = node.get("lat", ""), node.get("lon", "")
    if not all(re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?", n) for n in (lat, lon)):
        raise ValueError("Missing or invalid coordinates")
    if not (-90 <= Decimal(lat) <= 90 and -180 <= Decimal(lon) < 180):
        raise ValueError("Coordinates outside GPX bounds")
    return lat, lon


def merge(gpx, osm, relation, output, roles=()):
    doc = read(gpx)
    root = doc.getroot()
    data = read(osm).getroot()
    if root.tag != G+"gpx" or root.get("version") != "1.1" or not root.get("creator"):
        raise ValueError("Expected GPX 1.1 with creator")
    if data.tag != "osm" or not re.fullmatch("[1-9][0-9]*", relation):
        raise ValueError("Expected OSM XML and positive relation ID")
    matches = [r for r in data.iterchildren("relation") if r.get("id")==relation]
    if len(matches)!=1 or not matches[0].xpath('./tag[@k="type" and @v="route"]'):
        raise ValueError("Expected one matching route relation")

    selected = {}
    for m in matches[0].iterchildren("member"):
        role = m.get("role","")
        if m.get("type")=="node" and (not roles or role in roles):
            ref = m.get("ref","")
            if not re.fullmatch("[1-9][0-9]*",ref):
                raise ValueError("Invalid member ID")
            selected.setdefault(ref, set()).add(role or "node")
    if not selected:
        raise ValueError("No matching direct node members")
    nodes = {}
    for node in data.iterchildren("node"):
        ref = node.get("id")
        if ref in selected:
            if ref in nodes:
                raise ValueError("Duplicate node definition "+ref)
            nodes[ref] = node

    existing = set()
    for w in root.iterchildren(G+"wpt"):
        for link in w.iterchildren(G+"link"):
            match = re.fullmatch(r"https?://(?:www\.)?openstreetmap\.org/node/([0-9]+)/?",link.get("href",""))
            if match:
                existing.add(match[1])
    pos = next((i for i,e in enumerate(root) if e.tag in (G+"rte",G+"trk",G+"extensions")),len(root))
    count = 0
    for ref, member_roles in selected.items():
        if ref in existing:
            continue
        if ref not in nodes:
            raise ValueError("Missing OSM node "+ref)
        node = nodes[ref]
        lat, lon = coords(node)
        label = ", ".join(sorted(member_roles))
        tags = {t.get("k"): t.get("v") for t in node.iterchildren("tag")}
        w = xml.Element(G+"wpt",lat=lat,lon=lon)
        xml.SubElement(w,G+"name").text = tags.get("name") or tags.get("ref") or f"{label} #{ref}"
        xml.SubElement(w,G+"desc").text = f"OSM relation {relation} · {label}"
        xml.SubElement(w,G+"src").text = "© OpenStreetMap contributors (ODbL)"
        xml.SubElement(w,G+"link",href=OSM+ref)
        xml.SubElement(w,G+"type").text = label
        root.insert(pos+count,w)
        count += 1
    raw = xml.tostring(doc,encoding="UTF-8",xml_declaration=True)
    with output.open("xb") as f:
        f.write(raw)
    return count


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("gpx",type=Path)
    p.add_argument("osm",type=Path)
    p.add_argument("relation")
    p.add_argument("output",type=Path,help="new GPX file")
    p.add_argument("--role",action="append",help="exact role, repeatable (default all)")
    args = p.parse_args()
    try:
        print(merge(args.gpx,args.osm,args.relation,args.output,args.role),"waypoints added")
    except (ValueError,OSError,xml.XMLSyntaxError) as err:
        p.error(str(err))
