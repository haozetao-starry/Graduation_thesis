"""Extract text from a .docx file without requiring python-docx.
DOCX is a ZIP file containing XML - we can extract text from the XML directly.
"""
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

docx_path = sys.argv[1]

with ZipFile(docx_path, 'r') as z:
    xml_content = z.read('word/document.xml')

root = ET.fromstring(xml_content)
ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}

paragraphs = []
for p in root.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'):
    texts = []
    for t in p.iter('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t'):
        if t.text:
            texts.append(t.text)
    line = ''.join(texts)
    paragraphs.append(line)

for p in paragraphs:
    print(p)
