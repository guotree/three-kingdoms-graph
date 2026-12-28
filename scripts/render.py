# SPDX-License-Identifier: GPL-3.0-only
"""从人物关系数据和谱系生成离线 HTML 和逐回 Markdown。"""
import json

def pack_person(pid, person):
    packed = {key: person[key] for key in ('name', 'group', 'deg', 'first')}
    if pid != person['name']:
        packed['id'] = pid
    for key in ('zi', 'aliases', 'death', 'deathType', 'deathNote', 'deathContext', 'groupHist', 'note'):
        if person.get(key):
            packed[key] = person[key]
    if 'chs' in person:
        packed['chs'] = person['chs']
    return packed


def pack_proof(proof):
    packed = {'ch': proof['ch']}
    if 'q' in proof:
        packed['q'] = proof['q']
    packed['span'] = proof['span']
    if proof.get('evidence') != '底本原句':
        packed['ev'] = 1 if proof.get('evidence') == '校读本原句' else 2
    if proof.get('context'):
        packed['context'] = proof['context']
    if proof.get('clipped'):
        packed['clipped'] = True
    return packed


def pack_relation(relation):
    packed = {key: relation[key] for key in ('a', 'b', 'rel')}
    packed.update(pack_proof(relation))
    for key, display in (('aid', 'a'), ('bid', 'b')):
        if relation[key] != relation[display]:
            packed[key] = relation[key]
    if relation.get('roles'):
        packed['roles'] = relation['roles']
    if relation.get('src', 'auto') != 'auto':
        packed['src'] = relation['src']
    if relation.get('corroboration'):
        packed['corroboration'] = [pack_proof(proof) for proof in relation['corroboration']]
    return packed


def render_graph(template, data, trees):
    people = sorted(data['persons'].items(), key=lambda item: -item[1]['deg'])
    payload = {
        'persons': [pack_person(pid, person) for pid, person in people],
        'relations': [pack_relation(relation) for relation in data['relations']],
    }
    if data.get('edition') == 'public':
        payload['edition'] = 'public'

    def script_json(value):
        return json.dumps(value, ensure_ascii=False, separators=(',', ':')).replace('<', r'\u003c')

    return template.replace('/*__DATA__*/', script_json(payload)).replace('/*__TREES__*/', script_json(trees))


def display_person_id(pid):
    name, separator, qualifier = pid.partition('#')
    return f'{name}（{qualifier}）' if separator else name


def proof_detail(proof, public):
    if public:
        start, end = proof['span']
        return f"正文第{start + 1}–{end}字"
    return proof['q'].replace('|', '／')


def render_markdown(data, trees):
    people, rows = data['persons'], data['relations']
    public = data.get('edition') == 'public'
    intro = '公开版保留出处位置，省略原文引句。' if public else '据工作目录《三国演义.txt》一百二十回整理。'
    lines=['# 《三国演义》人物关系梳理','',f'{intro}共收录 {len(people)} 个人物条目、{len(rows)} 条关系。文末可按回目查每一条记录，或直接搜索姓名。','', '## 从六组人物读全书','',
    '**汉室与外戚（第1–24回）**　何进是何太后之兄，刘辩是何太后之子，刘协则为王美人所生。董卓入京后废刘辩、立刘协。王允利用董卓与义子吕布之间的裂痕除掉董卓。到衣带诏一案，献帝又借董承联络刘备等人，宫廷亲缘成了联络朝外力量的渠道。','',
    '**群雄争州（第5–40回）**　袁绍与袁术虽为兄弟，却各自争夺盟主地位。袁绍死后，袁谭与袁尚争袭，袁谭向曹操求援，父辈的曹袁对抗因而转为曹操介入袁氏家争。荆州也有相似的继承局面：刘琦、刘琮同为刘表之子，蔡夫人与蔡瑁支持刘琮，刘琦则向诸葛亮问计，出守江夏。','',
    '**曹魏宗室（第1、5、78–80、106–114回）**　曹腾收养曹嵩，曹嵩是曹操之父。曹氏、夏侯氏的宗亲关系解释了曹仁、曹洪、夏侯惇、夏侯渊为何在起兵时便带人来助。帝位传承要分三支看：曹丕之子曹叡收养曹芳；曹丕的另一子曹霖生曹髦；曹操之子曹宇生曹奂。曹髦与曹奂先后即位，分属不同父系支脉。','',
    '**蜀汉的两代人（第1、28、36–38、81、85、92–96回）**　刘备、关羽、张飞结义。关平本为关定次子，拜关羽为父；刘封原姓寇，拜刘备为父。两家的下一代中，关兴拜张苞为兄，张飞之女成为刘禅皇后。另一条传承从徐庶举荐诸葛亮开始，经刘备延请、白帝托孤，到诸葛亮收用姜维。前一条靠结义与婚姻维系，后一条靠举荐、托付与授业延续。','',
    '**东吴与孙刘联盟（第7、15、38、42–54、68、75–84回）**　孙坚死后，孙策依靠旧将与结义兄弟周瑜开拓江东，孙权承接父兄基业。鲁肃居间联络刘备，周瑜统兵抗曹；孙权之妹随后嫁刘备。荆州之争使姻亲成为敌手，关羽败亡，刘备东征。在夷陵阻击刘备的陆逊又是孙策的女婿。','',
    '**司马氏与三国归晋（第106–120回）**　司马懿与曹爽同受托孤，后来发动政变。司马师、司马昭是司马懿之子，司马攸是司马昭之子，过继给司马师。灭蜀时，邓艾与钟会同为魏将，却因争功猜忌而分裂；姜维一度与钟会联手，试图复蜀。司马炎继父司马昭之位，受曹奂禅让，最终由晋军灭吴。','',
    ]
    lines.extend(['## 查表口径','', '人物可在不同回目变换阵营。势力栏供检索，最早收录回指本表中最早的一条关系。甲乙表示关系双方，主从、杀伐与师承的方向须结合当回上下文判断。单次交战也可记作敌对。卒回栏标有“追述”时，所列回目是原文交代卒讯的回目。',''])
    if public:
        lines.extend(['字位从所标版本该回正文的第一个字算起，保留标点，略去标题和空白。另证列在主证下方。', ''])
    else:
        lines.extend(['底本有局部乱码，校读时参照了另一份一百二十回电子文本。下表主证与补证均在所标版本、回目的正文中连续且唯一匹配（不含回目标题，忽略空白）。匹配说明文字出处，关系的判断仍需看说话人及前后文。另证未标版本时与底本相同。[校读参照文本](https://github.com/enix223/nlp-course/tree/master/data/chinese-novels)', ''])
    lines.extend(['## 人物辨析' if public else '## 分段稿回查补订','', '第53回交代黄忠原为刘表帐下中郎将，与刘磐守长沙，后来才事韩玄。第57回周瑜死后，孙权厚恤其子周循、周胤。第77回擒关羽的是潘璋部将马忠；第101回与杨仪同受诸葛亮密计的是蜀将马忠，索引分列两人。','', '魏延之死见第105回：诸葛亮生前授计，杨仪依计行事，举刀者是马岱。第113回孙休下令处死孙綝，张布带他下殿行刑。第114回曹髦出讨司马昭，在贾充阵前被成济刺死。逐回表分别记录人物在事件中的具体关系。', ''])
    if not public:
        lines.extend(['补订条目列出当回连续原文；同一关系的补充出处收在对应条目后。异名、称呼、未成婚约及诈称按具体语境判断。', ''])
    lines.extend(['## 家族谱系', ''])

    def branch(node, level):
        parts = [node['n']]
        for key in ('t', 'sp'):
            if node.get(key):
                parts.append(node[key])
        lines.append('  ' * level + '- ' + ' '.join(parts))
        for child in node.get('kids', []):
            branch(child, level + 1)

    for tree in trees:
        lines.extend(['### '+tree['title'],''])
        for node in tree['roots']: branch(node,0)
        lines.append('')
    lines.extend(['## 人物索引','','| 人物 | 表字 | 势力 | 活跃回目 | 卒回 | 关系条数 | 简介 |','|---|---|---|---|---|---:|---|'])
    for pid, p in sorted(people.items(), key=lambda item: -item[1]['deg']):
        chs = p['chs']
        span = '—' if not chs else str(chs[0]) if len(chs) == 1 else f"{chs[0]}–{chs[-1]}"
        dcol = f"第{p['death']}回{p.get('deathContext', '')}({p.get('deathType', '')})" if p.get('death') else '—'
        nt = (p.get('note') or '').replace('|', '／')
        lines.append(f"| {display_person_id(pid)} | {p.get('zi') or '—'} | {p['group']} | {span} | {dcol} | {p['deg']} | {nt} |")
    lines.extend(['','## 逐回关系明细',''])
    column = '正文位置' if public else '文字线索'
    for ch in range(1,121):
        entries=[r for r in rows if r['ch']==ch]
        lines.extend([f'### 第{ch}回','',f'| 甲 | 关系 | 乙 | 出处状态 | {column} |','|---|---|---|---|---|'])
        for r in entries:
            details = [proof_detail(r, public)]
            for x in r.get('corroboration', []):
                version = '·' + x['evidence'] if public or x['evidence'] == '校读本原句' else ''
                clipped = '（节选）' if x.get('clipped') else ''
                details.append(f"{x.get('context','另证')}·第{x['ch']}回{version}{clipped}：{proof_detail(x, public)}")
            category=r['rel']
            if 'roles' in r:category+=f"（甲为{r['roles']['a']}，乙为{r['roles']['b']}）"
            evidence = r['evidence'] + ('节选' if r.get('clipped') else '')
            if r.get('context'):
                evidence += ' · ' + r['context']
            columns = (display_person_id(r['aid']), category, display_person_id(r['bid']), evidence, '<br>'.join(details))
            lines.append('| ' + ' | '.join(columns) + ' |')
        lines.append('')
    return '\n'.join(lines)
