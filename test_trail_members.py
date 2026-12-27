import tempfile
import unittest
from pathlib import Path
from lxml import etree as xml
from trail_members import G, merge

ROOT = Path(__file__).resolve().parent


class Tests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        folder = Path(temp.name)
        self.gpx = ROOT/"example.gpx"
        self.osm = folder/"地图.osm"
        self.source = (ROOT/"example.osm").read_bytes()
        self.osm.write_bytes(self.source)
        self.out = folder/"路线.gpx"

    def test_preservation(self):
        self.assertEqual(merge(self.gpx,self.osm,"42",self.out),2)
        self.assertEqual(self.out.read_bytes(),(ROOT/"expected.gpx").read_bytes())
        original = xml.parse(str(self.gpx)).getroot()
        result = xml.parse(str(self.out)).getroot()
        self.assertEqual([xml.QName(e).localname for e in result],
                         ["metadata","wpt","wpt","wpt","rte","trk","extensions"])
        self.assertEqual([n.text for n in result.findall(G+"wpt/"+G+"name")],
                         ["Original","地图 & Map","start #12"])
        for i in (3,2):
            result.remove(result[i])
        self.assertEqual(xml.tostring(result),xml.tostring(original))

    def test_filter(self):
        self.assertEqual(merge(self.gpx,self.osm,"42",self.out,["information"]),1)
        self.assertNotIn(b"start #12",self.out.read_bytes())
        with self.assertRaises(ValueError):
            merge(self.gpx,self.osm,"42",self.out.with_suffix(".new"),["unknown"])

    def test_repeat(self):
        merge(self.gpx,self.osm,"42",self.out)
        other = self.out.with_suffix(".new")
        self.assertEqual(merge(self.out,self.osm,"42",other),0)
        self.assertEqual(self.out.read_bytes(),other.read_bytes())

    def test_bad_nodes(self):
        for raw in [b'lon="180"',b'lon="nan"',b'lon="2e3"',b'']:
            self.osm.write_bytes(self.source.replace(b'lon="0.03"',raw))
            with self.assertRaises(ValueError):
                merge(self.gpx,self.osm,"42",self.out)
            self.assertFalse(self.out.exists())

    def test_missing(self):
        self.osm.write_bytes(self.source.replace(b'id="12"',b'id="20"'))
        for key in ("42","99","-1"):
            with self.assertRaises(ValueError):
                merge(self.gpx,self.osm,key,self.out)
        self.assertFalse(self.out.exists())

    def test_refusal(self):
        with self.assertRaises(FileExistsError):
            merge(self.gpx,self.osm,"42",self.osm)
        self.assertEqual(self.osm.read_bytes(),self.source)
        for data in [b"<osm",b"<!DOCTYPE osm>"+self.source,self.source.replace(b'id="12"',b'id="11"')]:
            self.osm.write_bytes(data)
            with self.assertRaises((ValueError,xml.XMLSyntaxError)):
                merge(self.gpx,self.osm,"42",self.out)
            self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
