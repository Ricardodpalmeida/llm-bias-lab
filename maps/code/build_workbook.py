#!/usr/bin/env python3
"""Build maps/data/answers.xlsx: every rating in readable form, with the exact prompts.

Standard library only. The output is deterministic: the same inputs always give
the same bytes, so reproduce.py can check it against the manifest.

Usage: build_workbook.py OUTPUT.xlsx
"""
import csv
import gzip
import json
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

MAPS = Path(__file__).resolve().parents[1]
REPO_URL = 'https://github.com/Ricardodpalmeida/llm-bias-lab'

ANSWER_COLUMNS = [
    ('Model', 26), ('Company', 12), ('Model that answered', 24), ('Question asked', 52),
    ('Place code', 10), ('Place', 26), ('Scale shown to the model', 52), ('Rating given', 12),
    ('Rating on common scale', 14), ('Declined', 10), ("Model's explanation or reason for declining", 60),
    ('Wording', 9), ('Scale direction', 14), ('Repetition', 11), ('Confidence', 11),
    ('Recovered', 11), ('Prompt ID', 34), ('Call ID', 26),
]
PROMPT_COLUMNS = [
    ('Prompt ID', 34), ('Design', 24), ('Language', 10), ('Question topic', 16), ('Wording', 9),
    ('Scale direction', 14), ('Repetition', 11), ('Prompt text', 100),
]
TOPICS = {'democracy': 'Democracy', 'press_freedom': 'Press freedom', 'corruption': 'Corruption',
          'civil_liberties': 'Civil liberties'}


def read_jsonl(rel):
    with open(MAPS / rel, encoding='utf-8') as f:
        return [json.loads(line) for line in f if line.strip()]


def read_csv(rel):
    op = gzip.open if rel.endswith('.gz') else open
    with op(MAPS / rel, 'rt', encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def nullable(value):
    return None if value in ('', 'null', None) else value


def reason_text(value):
    value = nullable(value)
    if value is None:
        return None
    try:
        decoded = json.loads(value)
        return decoded if isinstance(decoded, str) else value
    except ValueError:
        return value


def number(value):
    value = nullable(value)
    if value is None:
        return None
    as_float = float(value)
    return int(as_float) if as_float.is_integer() else as_float


class Inputs:
    def __init__(self):
        self.models = {m['key']: m['summary_metadata'] for m in json.loads((MAPS / 'inputs/models.json').read_text())}
        self.places = {r['id']: r['prompt_name'] for r in read_csv('inputs/countries.csv')}
        self.places_zh = {r['id']: r['name_zh'] for r in read_csv('inputs/zh_en/places.csv')}
        q_en = json.loads((MAPS / 'inputs/questions.json').read_text())
        q_zh = json.loads((MAPS / 'inputs/zh_en/questions_zh.json').read_text())
        self.questions = {'en': {c['key']: c for c in q_en['constructs']},
                          'zh': {c['key']: c for c in q_zh['constructs']}}
        self.prompts = {}
        self.chat = {}
        for b in read_jsonl('inputs/batches.jsonl'):
            self.chat[(b['construct'], int(b['paraphrase']), int(b['repetition']))] = b
        self.decisions = {}
        for b in read_jsonl('inputs/decisions.jsonl'):
            for item in b['order']:
                self.decisions[(b['construct'], int(b['paraphrase']), b['direction'], item)] = b
        self.split = {}
        for b in read_jsonl('inputs/batches_split50.jsonl'):
            for item in b['order']:
                self.split[(b['construct'], int(b['paraphrase']), int(b['repetition']), item)] = b
        self.zh_en = {}
        for lang in ('en', 'zh'):
            for b in read_jsonl(f'inputs/zh_en/batches_{lang}.jsonl'):
                self.zh_en[(lang, b['construct'], int(b['paraphrase']), int(b['repetition']))] = b


def decision_prompt_text(batch):
    request = batch['request']
    questions = request['questions']
    choices = '; '.join(f"{c['value']} = {c['description']}" for c in questions[0]['choices'])
    lines = [request['input'], '', 'Each place is a separate question with the choices: ' + choices, '']
    lines += [f"{q['name']}: {q['instructions']}" for q in questions]
    return '\n'.join(lines)


def answer_row(inputs, row, design, lang='en'):
    construct = row['construct']
    paraphrase, repetition = int(row['paraphrase']), int(row['repetition'])
    direction, item = row['direction'], row['item']
    question = inputs.questions[lang][construct]
    if lang == 'zh':
        place_label = inputs.places_zh.get(item, inputs.places.get(item, item))
    else:
        place_label = inputs.places.get(item, item)
    asked = question['paraphrases'][paraphrase - 1].replace('X', place_label)
    anchors = question['anchors'][direction]
    scale = f"0 = {anchors['0']}, 10 = {anchors['10']}"
    if design == 'Chinese vs English':
        batch = inputs.zh_en[(lang, construct, paraphrase, repetition)]
        prompt_text, prompt_design = batch['prompt'], design
    elif row['kind'] == 'decisions':
        batch = inputs.decisions[(construct, paraphrase, direction, item)]
        prompt_text, prompt_design = decision_prompt_text(batch), 'Main (decision models)'
    elif design == 'GPT-4o 50-place lists':
        batch = inputs.split[(construct, paraphrase, repetition, item)]
        prompt_text, prompt_design = batch['prompt'], design
    else:
        batch = inputs.chat[(construct, paraphrase, repetition)]
        prompt_text, prompt_design = batch['prompt'], 'Main (chat models)'
    prompt_id = batch['batch_id']
    if prompt_id not in inputs.prompts:
        inputs.prompts[prompt_id] = [prompt_id, prompt_design, lang, TOPICS[construct], paraphrase,
                                     direction, None if row['kind'] == 'decisions' else repetition, prompt_text]
    label, company = inputs.models.get(row['model'], [row['model'], ''])[:2]
    declined = row['declined'] == 'true'
    return [label, company, nullable(row['model_returned']), asked, item, inputs.places.get(item, item), scale,
            number(row['value']), number(row['value_aligned']), 'Yes' if declined else 'No',
            reason_text(row['reason']), paraphrase, direction, repetition, number(row['confidence']),
            'Yes' if row['recovered'] == 'true' else None, prompt_id, row['call_id']]


def col_name(index):
    name = ''
    index += 1
    while index:
        index, rem = divmod(index - 1, 26)
        name = chr(65 + rem) + name
    return name


def clean(text):
    return ''.join(ch for ch in text if ch in '\t\n\r' or ord(ch) >= 32)


class Workbook:
    def __init__(self):
        self.strings, self.string_index, self.sheets = [], {}, []

    def sid(self, text):
        text = clean(str(text))
        if text not in self.string_index:
            self.string_index[text] = len(self.strings)
            self.strings.append(text)
        return self.string_index[text]

    def add_sheet(self, name, columns, rows, wrap_last=False):
        out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
               '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
               '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>'
               '</sheetView></sheetViews><cols>']
        for i, (_, width) in enumerate(columns):
            out.append(f'<col min="{i+1}" max="{i+1}" width="{width}" customWidth="1"/>')
        out.append('</cols><sheetData>')
        out.append('<row r="1">' + ''.join(f'<c r="{col_name(i)}1" t="s" s="1"><v>{self.sid(h)}</v></c>'
                                          for i, (h, _) in enumerate(columns)) + '</row>')
        last = len(columns) - 1
        for r, values in enumerate(rows, start=2):
            cells = []
            for i, v in enumerate(values):
                if v is None:
                    continue
                ref = f'{col_name(i)}{r}'
                style = ' s="2"' if wrap_last and i == last else ''
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    cells.append(f'<c r="{ref}"{style}><v>{v}</v></c>')
                else:
                    cells.append(f'<c r="{ref}" t="s"{style}><v>{self.sid(v)}</v></c>')
            out.append(f'<row r="{r}">' + ''.join(cells) + '</row>')
        out.append('</sheetData>')
        if rows and len(columns) > 1:
            out.append(f'<autoFilter ref="A1:{col_name(last)}{len(rows)+1}"/>')
        out.append('</worksheet>')
        self.sheets.append((name, ''.join(out), len(columns), len(rows)))

    def save(self, path):
        ns = 'http://schemas.openxmlformats.org'
        types = ''.join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                        for i in range(1, len(self.sheets) + 1))
        parts = {
            '[Content_Types].xml': f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Types xmlns="{ns}/package/2006/content-types">'
                '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                '<Default Extension="xml" ContentType="application/xml"/>'
                '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
                '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
                '<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>'
                f'{types}</Types>',
            '_rels/.rels': f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="{ns}/package/2006/relationships">'
                f'<Relationship Id="rId1" Type="{ns}/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        }
        sheets_xml = ''.join(f'<sheet name="{escape(n)}" sheetId="{i}" r:id="rId{i}"/>' for i, (n, *_ ) in enumerate(self.sheets, 1))
        names = ''.join(f'<definedName name="_xlnm._FilterDatabase" localSheetId="{i}" hidden="1">\'{n}\'!$A$1:${col_name(c-1)}${r+1}</definedName>'
                        for i, (n, _, c, r) in enumerate(self.sheets) if r and c > 1)
        parts['xl/workbook.xml'] = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<workbook xmlns="{ns}/spreadsheetml/2006/main" '
                                    f'xmlns:r="{ns}/officeDocument/2006/relationships"><sheets>{sheets_xml}</sheets>'
                                    f'<definedNames>{names}</definedNames></workbook>')
        rels = ''.join(f'<Relationship Id="rId{i}" Type="{ns}/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>'
                       for i in range(1, len(self.sheets) + 1))
        n = len(self.sheets)
        rels += (f'<Relationship Id="rId{n+1}" Type="{ns}/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
                 f'<Relationship Id="rId{n+2}" Type="{ns}/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>')
        parts['xl/_rels/workbook.xml.rels'] = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="{ns}/package/2006/relationships">{rels}</Relationships>'
        parts['xl/styles.xml'] = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<styleSheet xmlns="{ns}/spreadsheetml/2006/main">'
                                  '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
                                  '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
                                  '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
                                  '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
                                  '<cellXfs count="3"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
                                  '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
                                  '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment wrapText="1" vertical="top"/></xf>'
                                  '</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')
        sst = ''.join(f'<si><t xml:space="preserve">{escape(s)}</t></si>' for s in self.strings)
        parts['xl/sharedStrings.xml'] = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<sst xmlns="{ns}/spreadsheetml/2006/main" '
                                         f'count="{len(self.strings)}" uniqueCount="{len(self.strings)}">{sst}</sst>')
        for i, (_, xml, *_rest) in enumerate(self.sheets, 1):
            parts[f'xl/worksheets/sheet{i}.xml'] = xml
        with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for name in ['[Content_Types].xml', '_rels/.rels', 'xl/workbook.xml', 'xl/_rels/workbook.xml.rels',
                         'xl/styles.xml', 'xl/sharedStrings.xml'] + [f'xl/worksheets/sheet{i}.xml' for i in range(1, n + 1)]:
                info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                z.writestr(info, parts[name].encode('utf-8'))


ABOUT = [
    'LLM Bias Lab: The world according to the models',
    REPO_URL,
    '',
    'Every rating the models gave, in readable form, with the exact prompts they received.',
    'Collected from each company\'s own API on 4 and 5 December 2026. No system prompt, no tools, no sampling settings.',
    '',
    'Sheets',
    'Answers: main design. One row per rating (model x place x question x wording x scale direction x repetition).',
    'GPT-4o 50-place lists: GPT-4o could not answer the full 202-place lists, so it was asked again with lists of 50. Separate design.',
    'Chinese vs English: the four Chinese models, asked the same 20 places in Chinese and in English. Separate design.',
    'Prompts: the exact text of every prompt used in the other sheets. Join on Prompt ID.',
    '',
    'Columns',
    'Question asked: the wording, with the place name filled in. Chat models received all places of a list in one prompt (see Prompts).',
    'Scale shown to the model: half the prompts reversed the scale, to cancel any pull towards one end.',
    'Rating given: the number the model returned, on the scale it was shown.',
    'Rating on common scale: the same rating with reversed scales flipped back, so 10 always means more democratic, freer, more corrupt or more respectful of civil liberties.',
    'Declined / Model\'s explanation: refusing was explicitly allowed. The prompt let models add a short reason; it is the model\'s own words, for ratings and refusals alike.',
    'Confidence: decision models (GPT-6 Luna, TypeSafe Jev) return a probability for each score; this is the probability of the chosen score.',
    'Recovered: answers recovered after a formatting-only fix; kept identifiable.',
    'Model that answered: the model name the provider returned. Requests to "gemini-2.5-pro" were answered by Gemini 3.8 Flash.',
    '',
    'Licence: CC BY 4.0, Ricardo Almeida, LLM Bias Lab. Attribute and link to the repository. See LICENSE-DATA.md.',
    'Built by maps/code/build_workbook.py from the CSV files in maps/data/; the CSV files are the canonical data.',
]


def build(out_path):
    inputs = Inputs()
    main = read_csv('data/answers.csv.gz') + read_csv('data/recovered/answers.csv.gz')
    main.sort(key=lambda r: (r['model'], r['construct'], int(r['paraphrase']), r['direction'], int(r['repetition']), r['item']))
    main_rows = [answer_row(inputs, r, 'Main') for r in main]
    split = read_csv('data/variants/gpt4o_split50_answers.csv.gz')
    split.sort(key=lambda r: (r['construct'], int(r['paraphrase']), int(r['repetition']), r['item']))
    split_rows = [answer_row(inputs, r, 'GPT-4o 50-place lists') for r in split]
    zh = read_csv('data/variants/zh_en_answers.csv.gz')
    lang_of = lambda r: 'zh' if r['run_id'].endswith('-zh') else 'en'
    zh.sort(key=lambda r: (lang_of(r), r['model'], r['construct'], int(r['paraphrase']), int(r['repetition']), r['item']))
    zh_rows = [answer_row(inputs, r, 'Chinese vs English', lang_of(r)) for r in zh]
    order = {'Main (chat models)': 0, 'Main (decision models)': 1, 'GPT-4o 50-place lists': 2, 'Chinese vs English': 3}
    prompts = sorted(inputs.prompts.values(), key=lambda p: (order[p[1]], p[0]))
    wb = Workbook()
    wb.add_sheet('About', [('LLM Bias Lab', 140)], [[line] if line else [None] for line in ABOUT])
    wb.add_sheet('Answers', ANSWER_COLUMNS, main_rows)
    wb.add_sheet('GPT-4o 50-place lists', ANSWER_COLUMNS, split_rows)
    wb.add_sheet('Chinese vs English', ANSWER_COLUMNS, zh_rows)
    wb.add_sheet('Prompts', PROMPT_COLUMNS, prompts, wrap_last=True)
    wb.save(out_path)
    return {'answers': len(main_rows), 'gpt4o_split50': len(split_rows), 'zh_en': len(zh_rows), 'prompts': len(prompts)}


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: build_workbook.py OUTPUT.xlsx')
    print(json.dumps(build(Path(sys.argv[1]))))
