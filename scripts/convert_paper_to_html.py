"""
Converts FINAL_RESEARCH_PAPER.md to a publication-grade FINAL_RESEARCH_PAPER.html
optimized for printing to PDF via headless Microsoft Edge.
"""
import re
import os

with open('FINAL_RESEARCH_PAPER.md', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.split('\n')
in_code = False
in_table = False

css = """
@page {
    size: A4;
    margin: 18mm 16mm;
}
body {
    font-family: 'Times New Roman', Times, serif;
    font-size: 9.8pt;
    line-height: 1.38;
    color: #111;
    margin: 0;
    padding: 0;
}
h1.title {
    font-size: 15.5pt;
    font-weight: bold;
    text-align: center;
    margin-top: 5px;
    margin-bottom: 12px;
    line-height: 1.25;
}
.metadata {
    text-align: center;
    font-size: 9.5pt;
    margin-bottom: 22px;
    line-height: 1.4;
    color: #222;
}
.metadata strong {
    color: #000;
}
h2 {
    font-size: 11pt;
    font-weight: bold;
    text-transform: uppercase;
    border-bottom: 1px solid #222;
    padding-bottom: 2px;
    margin-top: 18px;
    margin-bottom: 8px;
    break-after: avoid;
}
h3 {
    font-size: 10pt;
    font-weight: bold;
    margin-top: 14px;
    margin-bottom: 4px;
    break-after: avoid;
}
h4 {
    font-size: 9.5pt;
    font-weight: bold;
    font-style: italic;
    margin-top: 10px;
    margin-bottom: 4px;
    break-after: avoid;
}
p {
    margin-top: 0;
    margin-bottom: 7px;
    text-align: justify;
    text-justify: inter-word;
}
hr {
    border: 0;
    border-top: 0.5px solid #bbb;
    margin: 14px 0;
}
table {
    width: 100%;
    border-collapse: collapse;
    margin: 12px 0;
    font-size: 7.8pt;
    break-inside: avoid;
}
th, td {
    border: 1px solid #555;
    padding: 4px 5px;
    text-align: left;
    vertical-align: top;
}
th {
    background-color: #f2f3f4;
    font-weight: bold;
    text-align: center;
}
pre {
    background-color: #f8f9fa;
    border: 1px solid #ddd;
    padding: 6px 10px;
    font-family: 'Courier New', Courier, monospace;
    font-size: 8pt;
    overflow-x: auto;
    margin: 8px 0;
    white-space: pre-wrap;
    break-inside: avoid;
}
code {
    font-family: 'Courier New', Courier, monospace;
    font-size: 8.5pt;
    background: #f4f4f4;
    padding: 1px 3px;
    border-radius: 2px;
}
ul, ol {
    margin-top: 3px;
    margin-bottom: 7px;
    padding-left: 22px;
}
li {
    margin-bottom: 3px;
}
.figure-container {
    text-align: center;
    margin: 14px 0;
    break-inside: avoid;
}
.figure-container img {
    max-width: 95%;
    height: auto;
    border: 1px solid #ccc;
    border-radius: 2px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}
.caption {
    font-size: 8.5pt;
    font-style: italic;
    color: #333;
    margin-top: 5px;
    text-align: center;
}
"""

out = [
    '<!DOCTYPE html>',
    '<html lang="en">',
    '<head>',
    '<meta charset="utf-8">',
    '<title>Hybrid BB84 QKD and AES-256-GCM for MQTT IoT</title>',
    f'<style>{css}</style>',
    '</head>',
    '<body>'
]

i = 0
in_metadata = False

while i < len(lines):
    line = lines[i]
    
    # Code blocks
    if line.startswith('```'):
        if in_code:
            out.append('</pre>')
            in_code = False
        else:
            out.append('<pre>')
            in_code = True
        i += 1
        continue
    if in_code:
        out.append(line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))
        i += 1
        continue

    # Image markdown: ![alt](url)
    img_match = re.match(r'^!\[(.*?)\]\((.*?)\)$', line.strip())
    if img_match:
        alt, src = img_match.groups()
        # Normalise local paths to relative
        src_clean = src.replace('file:///c:/Users/bhuta/Desktop/Major_Project(2027)/', '')
        out.append(f'<div class="figure-container"><img src="{src_clean}" alt="{alt}"></div>')
        i += 1
        continue

    # Captions: *Figure X: ...*
    if line.strip().startswith('*Figure') and line.strip().endswith('*'):
        cap_text = line.strip()[1:-1]
        out.append(f'<p class="caption">{cap_text}</p>')
        i += 1
        continue

    # Tables
    if line.strip().startswith('|') and line.strip().endswith('|'):
        cells = [c.strip() for c in line.strip()[1:-1].split('|')]
        if not in_table:
            out.append('<table>')
            in_table = True
            out.append('<thead><tr>' + ''.join(f'<th>{c}</th>' for c in cells) + '</tr></thead><tbody>')
            i += 1
            if i < len(lines) and '---' in lines[i]:
                i += 1
            continue
        else:
            if '---' in line:
                i += 1
                continue
            out.append('<tr>' + ''.join(f'<td>{c}</td>' for c in cells) + '</tr>')
            i += 1
            continue
    elif in_table:
        out.append('</tbody></table>')
        in_table = False

    # Title & Metadata
    if line.startswith('# 1. Title:'):
        title_text = line.replace('# 1. Title:', '').strip()
        out.append(f'<h1 class="title">{title_text}</h1>')
        out.append('<div class="metadata">')
        in_metadata = True
        i += 1
        continue
    
    if in_metadata:
        if line.strip() == '---':
            out.append('</div>')
            in_metadata = False
            i += 1
            continue
        if line.strip() != '':
            out.append(f'<div>{line.strip()}</div>')
        i += 1
        continue

    # Horizontal rule
    if line.strip() == '---':
        out.append('<hr>')
        i += 1
        continue

    # Headings
    if line.startswith('## '):
        out.append(f'<h2>{line[3:].strip()}</h2>')
    elif line.startswith('### '):
        out.append(f'<h3>{line[4:].strip()}</h3>')
    elif line.startswith('#### '):
        out.append(f'<h4>{line[5:].strip()}</h4>')
    elif line.strip().startswith('- '):
        out.append(f'<ul><li>{line.strip()[2:]}</li></ul>')
    elif re.match(r'^\d+\.\s', line.strip()):
        content = re.sub(r'^\d+\.\s', '', line.strip())
        out.append(f'<ol><li>{content}</li></ol>')
    elif line.strip() == '':
        pass
    else:
        out.append(f'<p>{line.strip()}</p>')
    i += 1

if in_table:
    out.append('</tbody></table>')
if in_code:
    out.append('</pre>')

out.append('</body></html>')

full_html = '\n'.join(out)
full_html = re.sub(r'</ul>\s*<ul>', '', full_html)
full_html = re.sub(r'</ol>\s*<ol>', '', full_html)
full_html = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', full_html)
full_html = re.sub(r'\*(.*?)\*', r'<i>\1</i>', full_html)
full_html = re.sub(r'`(.*?)`', r'<code>\1</code>', full_html)

with open('FINAL_RESEARCH_PAPER.html', 'w', encoding='utf-8') as f:
    f.write(full_html)

print('Successfully generated FINAL_RESEARCH_PAPER.html')
