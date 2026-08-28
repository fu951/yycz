# -*- coding: utf-8 -*-
"""提取 docx 文本（zip + xml）。"""
import sys, zipfile, re
sys.stdout.reconfigure(encoding="utf-8")
from xml.etree import ElementTree as ET

path = r"E:\智慧文旅项目\游愿成真\APP功能大纲.docx"
NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

with zipfile.ZipFile(path) as z:
    xml = z.read("word/document.xml").decode("utf-8")
root = ET.fromstring(xml)

body = root.find(NS+"body")
def para_text(p):
    texts = []
    for t in p.iter(NS+"t"):
        texts.append(t.text or "")
    return "".join(texts)

out = []
for el in body.iter():
    if el.tag == NS+"p":
        txt = para_text(el).strip()
        if txt:
            out.append(txt)
    elif el.tag == NS+"tbl":
        # crude: dump table rows concatenated
        pass

print("\n".join(out))
