# SPDX-License-Identifier: GPL-3.0-only
"""用公开数据构建静态站点和离线压缩包。仅依赖 Python 标准库。"""
import json
import zipfile
from collections import Counter
from pathlib import Path

from render import render_graph, render_markdown


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
SOURCES = ('LICENSE', 'README.md', 'SOURCES.md', 'assets/preview.webp',
           'data/relations.json', 'data/trees.json', 'src/template.html',
           'scripts/build.py', 'scripts/render.py')
PROOF_KEYS = {'ch', 'evidence', 'span', 'context', 'clipped'}
RELATION_KEYS = PROOF_KEYS | {'id', 'aid', 'bid', 'a', 'b', 'rel', 'roles', 'corroboration'}
PERSON_KEYS = {'name', 'group', 'deg', 'first', 'chs', 'note', 'zi', 'aliases',
               'death', 'deathType', 'deathNote', 'deathContext', 'groupHist'}


def validate(data, trees):
    if set(data) != {'edition', 'persons', 'relations'} or data['edition'] != 'public':
        raise ValueError('需要公开版数据')
    people = data['persons']
    ids, counts = set(), Counter()
    for row in data['relations']:
        rid = row['id']
        if rid in ids or row['aid'] == row['bid']:
            raise ValueError(f'重复关系 ID 或自环 {rid}')
        ids.add(rid)
        for side in ('a', 'b'):
            pid = row[side + 'id']
            if pid not in people or people[pid]['name'] != row[side]:
                raise ValueError(f'人物 ID 与姓名不符 {rid}')
            counts[pid] += 1
        if 'roles' in row and set(row['roles']) != {'a', 'b'}:
            raise ValueError(f'无效角色 {rid}')
        for i, proof in enumerate((row, *row.get('corroboration', []))):
            if proof.keys() - (PROOF_KEYS if i else RELATION_KEYS):
                raise ValueError(f'存在未声明字段 {rid}')
            start, end = proof['span']
            if not (1 <= proof['ch'] <= 120 and 0 <= start < end and proof['evidence']):
                raise ValueError(f'无效出处 {rid}')
    for pid, person in people.items():
        if person.keys() - PERSON_KEYS or counts[pid] != person['deg']:
            raise ValueError(f'人物字段或关系数错误 {pid}')

    def visit(node):
        if node.keys() - {'n', 'id', 't', 'sp', 'kids'} or node.get('id', node['n']) not in people:
            raise ValueError(f'谱系节点无效 {node["n"]}')
        for child in node.get('kids', []):
            visit(child)

    for tree in trees:
        if set(tree) != {'title', 'roots'}:
            raise ValueError('谱系字段无效')
        for node in tree['roots']:
            visit(node)


def main():
    files = {name: (ROOT / name).read_bytes() for name in SOURCES}
    data = json.loads(files['data/relations.json'])
    trees = json.loads(files['data/trees.json'])
    validate(data, trees)
    template = files['src/template.html'].decode('utf8')
    for placeholder in ('/*__DATA__*/', '/*__TREES__*/'):
        if template.count(placeholder) != 1:
            raise ValueError(f'模板需恰好包含一个 {placeholder}')
    html = render_graph(template, data, trees)
    # 单文件下载也附带完整许可证，保持离线可读。
    html += '\n<!--\n' + files['LICENSE'].decode('utf8') + '\n-->\n'
    files['index.html'] = html.encode()
    files['relations.md'] = render_markdown(data, trees).encode()
    site = DIST / 'site'
    site.mkdir(parents=True, exist_ok=True)
    (site / 'index.html').write_bytes(files['index.html'])
    (DIST / 'relations.md').write_bytes(files['relations.md'])
    with zipfile.ZipFile(DIST / 'three-kingdoms-graph.zip', 'w') as bundle:
        for name, content in sorted(files.items()):
            bundle.writestr(zipfile.ZipInfo(name), content, compress_type=zipfile.ZIP_DEFLATED,
                            compresslevel=9)
    print(f"{len(data['persons'])} 人，{len(data['relations'])} 条关系，{len(trees)} 支谱系")
    print('已生成 dist/site/index.html、dist/relations.md 和 dist/three-kingdoms-graph.zip')


if __name__ == '__main__':
    main()
