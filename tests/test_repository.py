"""Guard the public downloads, cross-references and getting-started example."""

import csv
from pathlib import Path
import re
import struct
import unittest
from urllib.parse import unquote
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
REGISTER = ROOT / "register"
BOOK = "GT7-Type-C-Telemetry.xlsx"
SHEETS = ("Fields", "Flags", "Codes", "Categories")
TABLES = ("rsr-0x168.csv", "udp-rates.csv", "0x154-by-car.csv", "powertrain-counts.csv")


def cell_value(cell, shared):
    if cell is None:
        return ""
    kind = cell.get("t")
    value = cell.findtext("{*}v", "")
    if kind == "s":
        return shared[int(value)]
    if kind == "inlineStr":
        return "".join(cell.find("{*}is").itertext())
    return value


def anchors(path):
    text = path.read_text(encoding="utf-8")
    headings = re.findall(r"^#{1,6} (.*)$", text, re.M)
    return set(re.findall(r'<a (?:name|id)="([^"]+)"', text)) | {
        re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")
        for heading in headings
    }


class RepositoryChecks(unittest.TestCase):
    def test_existing_downloads(self):
        names = [BOOK, *(name.lower() + ".csv" for name in SHEETS)]
        for directory, files in ((REGISTER, names), (ROOT / "evidence", TABLES)):
            for name in files:
                with self.subTest(file=name):
                    self.assertEqual((directory / name).read_bytes(), (ROOT / name).read_bytes())

    def test_workbook_matches_register(self):
        with ZipFile(REGISTER / BOOK) as workbook:
            self.assertIsNone(workbook.testzip())
            xml = ET.fromstring(workbook.read("xl/workbook.xml"))
            self.assertEqual(tuple(s.get("name") for s in xml.findall(".//{*}sheet")), SHEETS)
            shared = []
            if "xl/sharedStrings.xml" in workbook.namelist():
                strings = ET.fromstring(workbook.read("xl/sharedStrings.xml"))
                shared = ["".join(item.itertext()) for item in strings]
            for i, name in enumerate(SHEETS, 1):
                with self.subTest(sheet=name):
                    path = REGISTER / (name.lower() + ".csv")
                    with path.open(encoding="utf-8-sig", newline="") as stream:
                        data = list(csv.reader(stream))
                    sheet = ET.fromstring(workbook.read(f"xl/worksheets/sheet{i}.xml"))
                    table = ET.fromstring(workbook.read(f"xl/tables/table{i}.xml"))
                    self.assertEqual(table.get("ref"), f"A1:{chr(64 + len(data[0]))}{len(data)}")
                    self.assertFalse(sheet.findall(".//{*}f"))
                    cells = {c.get("r"): c for c in sheet.findall(".//{*}c")}
                    for row, values in enumerate(data, 1):
                        self.assertEqual(len(values), len(data[0]))
                        for col, expected in enumerate(values):
                            address = chr(65 + col) + str(row)
                            actual = cell_value(cells.get(address), shared)
                            self.assertEqual(actual, expected, f"{name} {address}")

    def test_local_links(self):
        for folder in (ROOT, *(ROOT / d for d in (
            "register", "docs", "research", "evidence", "scripts", "tests"
        ))):
            for source in folder.glob("*.md"):
                text = source.read_text(encoding="utf-8")
                for url in re.findall(r"\]\(([^)]+)\)", text):
                    if url.startswith(("https://", "http://")):
                        continue
                    with self.subTest(file=source.name, link=url):
                        name, _, fragment = unquote(url).partition("#")
                        target = (source.parent / name).resolve() if name else source
                        self.assertTrue(target.is_relative_to(ROOT) and target.is_file())
                        if fragment:
                            self.assertIn(fragment, anchors(target))

    def test_packet_example(self):
        guide = ROOT / "docs" / "README.md"
        source, = re.findall(r"```python\n(.*?)```", guide.read_text(encoding="utf-8"), re.S)
        namespace = {}
        exec(compile(source, str(guide), "exec"), namespace)
        read_packet = namespace["read_packet"]
        data = bytearray(368)
        data[:4] = b"0S7G"
        for fmt, offset, value in [
            ("i", 0x124, 3311), ("i", 0x070, 12345), ("f", 0x03C, 5500),
            ("f", 0x04C, 25), ("H", 0x08E, 0x0409), ("I", 0x140, 0x80000000),
        ]:
            struct.pack_into("<" + fmt, data, offset, value)
        data[0x091], data[0x13C] = 100, 102
        self.assertEqual(read_packet(bytes(data)), {
            "car_id": 3311, "packet_id": 12345, "rpm": 5500, "speed_kmh": 90,
            "state_bit_3": True, "throttle_bytes": (100, 102),
            "front_left_word": 0x80000000,
        })
        data[0x08E] = 1
        self.assertFalse(read_packet(data)["state_bit_3"])
        for bad in (data[:-1], data + b"\0", bytes(368)):
            with self.assertRaises(ValueError):
                read_packet(bad)
