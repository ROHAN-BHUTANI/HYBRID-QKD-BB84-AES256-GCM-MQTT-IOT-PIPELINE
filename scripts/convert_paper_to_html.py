import re

with open('FINAL_RESEARCH_PAPER.md', 'r', encoding='utf-8') as f:
    text = f.read()

lines = text.split('\n')
in_code = False
in_table = False

css = """
body {
    font-family: 'Times New Roman', Times, serif;
    font-size: 10pt;
    line-height: 1.35;
    color: #111;
    margin: 20mm 15mm;
}
h1.title {
    font-size: 16pt;
    font-weight: bold;
    text-align: center;
    margin-bottom: 8px;
    text-transform: uppercase;
}
.authors {
    text-align: center;
    font-size: 10.5pt;
    margin-bottom: 20px;
    font-style: italic;
}
h2 {
    font-size: 11.5pt;
    font-weight: bold;
    text-transform: uppercase;
    border-bottom: 1px solid #333;
    padding-bottom: 3px;
    margin-top: 18px;
    margin-bottom: 6px;
}
h3 {
    font-size: 10.5pt;
    font-weight: bold;
    margin-top: 12px;
    margin-bottom: 4px;
}
h4 {
    font-size: 10pt;
    font-weight: bold;
    font-style: italic;
    margin-top: 10px;
    margin-bottom: 4px;
}
p {
    margin-bottom: 6px;
    text-align: justify;
}
table {
    width: 100%;
    border-collapse: collapse;
    margin: 12px 0;
    font-size: 8pt;
}
th, td {
    border: 1px solid #777;
    padding: 4px 6px;
    text-align: left;
}
th {
    background-color: #f0f0f0;
    font-weight: bold;
}
pre {
    background-color: #f8f9fa;
    border: 1px solid #e9ecef;
    padding: 6px;
    font-family: 'Courier New', Courier, monospace;
    font-size: 8pt;
    overflow-x: auto;
    margin: 8px 0;
    white-space: pre-wrap;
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
    margin-bottom: 6px;
    padding-left: 20px;
}
li {
    margin-bottom: 2px;
}
@page {
    size: A4;
    margin: 12mm 15mm;
}
"""

out = ['<!DOCTYPE html>', '<html>', '<head>', '<meta charset="utf-8">', '<title>Hybrid BB84 QKD + AES-256-GCM + MQTT IoT Pipeline</title>', f'<style>{css}</style>', '</head>', '<body>']

i = 0
while i < len(lines):
    line = lines[i]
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

    # Headings
    if line.startswith('# '):
        out.append(f'<h1 class="title">{line[2:].strip()}</h1>')
    elif line.startswith('## '):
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
