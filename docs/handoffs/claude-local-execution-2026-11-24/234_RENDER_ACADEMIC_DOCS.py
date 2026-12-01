"""Local candidate renderer, after Report225. No network, database or submission.
Run with Python 3.11+, python-docx, Pandoc and LibreOffice already installed.
Produces draft review artifacts only; inspect every rendered page before use.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

from docx import Document
from docx.shared import Mm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def run(args):
    subprocess.run([str(x) for x in args], check=True, timeout=300)


def reference(path):
    with path.open('xb') as stream:
        subprocess.run(['pandoc', '--print-default-data-file=reference.docx'],
                       stdout=stream, check=True, timeout=30)
    d = Document(path)
    styles = {s.style_id: s for s in d.styles}
    for s in d.sections:
        s.page_width, s.page_height = Mm(210), Mm(297)
        s.top_margin = s.bottom_margin = Mm(18)
        s.left_margin = s.right_margin = Mm(17)
        s.header_distance = s.footer_distance = Mm(8)
        footer = s.footer.paragraphs[0]
        footer.alignment = 2
        footer.add_run('OrgResource  |  ')
        field = OxmlElement('w:fldSimple')
        field.set(qn('w:instr'), 'PAGE')
        footer._p.append(field)
    for name in ('Normal', 'BodyText', 'FirstParagraph', 'Compact'):
        if name not in styles:
            continue
        st = styles[name]
        st.font.name = 'Liberation Sans'
        st.font.size = Pt(10.5)
        st.font.color.rgb = RGBColor.from_string('172535')
        st.paragraph_format.space_after = Pt(5)
        st.paragraph_format.line_spacing = 1.15
    for i in range(1, 7):
        st = styles[f'Heading{i}']
        st.font.name = 'Liberation Sans'
        st.font.size = Pt(18 if i == 1 else 14 if i == 2 else 12)
        st.font.color.rgb = RGBColor.from_string('173B58')
        st.paragraph_format.keep_with_next = True
        st.paragraph_format.space_before = Pt(12)
        st.paragraph_format.space_after = Pt(6)
    for name in ('SourceCode', 'VerbatimChar'):
        if name in styles:
            styles[name].font.name = 'Liberation Mono'
            styles[name].font.size = Pt(9)
    d.save(path)


def convert(md, output, ref, scene_breaks):
    run(['pandoc', '--from=markdown-smart', '--to=docx', '--reference-doc='+str(ref), md, '-o', output])
    d = Document(output)
    scenes = []
    for p in d.paragraphs:
        match = re.match(r'^S(\d{2})\s+—\s+', p.text)
        if scene_breaks and p.style.style_id == 'Heading2' and match:
            p.paragraph_format.page_break_before = True
            scenes.append(int(match.group(1)))
    for table in d.tables:
        if table.rows:
            pr = table.rows[0]._tr.get_or_add_trPr()
            if pr.find(qn('w:tblHeader')) is None:
                pr.append(OxmlElement('w:tblHeader'))
    d.save(output)
    return scenes


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('staging', type=Path)
    p.add_argument('output', type=Path)
    args = p.parse_args()
    staging, out = args.staging.resolve(strict=True), args.output.resolve()
    if out.exists() or out == staging or staging in out.parents or out in staging.parents:
        raise ValueError('Use a fresh review directory separate from staging.')
    records = json.loads((staging/'preflight.json').read_text(encoding='utf-8'))
    by_kind = {r['kind']: r for r in records}
    if len(records) != 2 or set(by_kind) != {'guide', 'script'}:
        raise ValueError('Expected exact Report225 manifest.')
    for kind, counts in {'guide': (328, 1978), 'script': (121, 726)}.items():
        r = by_kind[kind]
        if (r['rows'], r['cells']) != counts or r['emittedCells'] != r['cells']:
            raise ValueError('Report225 inventory drift.')
        if sha(staging/(kind+'.md')) != r['markdownSha256']:
            raise ValueError('Staging hash mismatch.')
    out.mkdir(parents=False, exist_ok=False)
    ref = out/'review-reference.docx'
    reference(ref)
    guide, script = out/'OrgResource Project Guide.docx', out/'OrgResource Demonstration Script.docx'
    convert(staging/'guide.md', guide, ref, False)
    scenes = convert(staging/'script.md', script, ref, True)
    if scenes != list(range(1, 28)):
        raise ValueError('Scene headings changed; inspect and do not deliver.')
    profile = (out/'lo-profile').as_uri()
    run(['soffice', '-env:UserInstallation='+profile, '--headless', '--convert-to', 'pdf', '--outdir', out, guide, script])
    files = [guide, script, guide.with_suffix('.pdf'), script.with_suffix('.pdf')]
    if not all(x.is_file() and x.stat().st_size for x in files):
        raise ValueError('Render missing; inspect actual files.')
    receipt = {'status': 'RENDERED_UNREVIEWED', 'scenes': scenes,
               'files': {x.name: {'sha256': sha(x), 'bytes': x.stat().st_size} for x in files}}
    (out/'render-receipt.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
    print('Draft renders created; full text comparison and every-page visual review are required.')


if __name__ == '__main__':
    main()
