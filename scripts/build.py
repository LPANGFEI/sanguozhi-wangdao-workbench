# -*- coding: utf-8 -*-
"""构建配将工作台单文件 HTML。

用法: python scripts/build.py
输入: data/*.json（通用库：generals / tactics / troops / glossary / mechanics / guides / equipment / fit / lineup_notes / pvp_lineups；不读取本地个人档 personal/）
输出: 配将工作台.html（仓库根目录，双击即开）
"""
import datetime
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, 'data')
SRC = os.path.join(ROOT, 'src', 'workbench.template.html')
OUT = os.path.join(ROOT, '配将工作台.html')


def load(name):
    with open(os.path.join(DATA_DIR, name), encoding='utf-8') as f:
        return json.load(f)


RULE_ROLES = ('单体输出', '群攻输出', '持续伤害', '控制', '削弱', '治疗', '防护', '增益', '召唤', '反击', '驱散')


def validate(gens, tacs, troops, fit, guides_obj, mechanics_rules, lineup_notes, equipment):
    errs = []
    guides = guides_obj.get('guides', [])
    guide_cats = set(guides_obj.get('categories', []))
    gnames = {g['name'] for g in gens}
    tnames = {t['name'] for t in tacs}
    trnames = {t['name'] for t in troops}
    mech_ids = {r.get('id') for r in (mechanics_rules or [])}

    for t in tacs:
        rr = t.get('role')
        if not isinstance(rr, list) or not rr:
            errs.append('tactics %s 缺少 role 定位标签' % t.get('name'))
        else:
            for r in rr:
                if r not in RULE_ROLES:
                    errs.append('tactics %s role 不在词表: %s' % (t.get('name'), r))

    for name, f in fit['generals'].items():
        if name not in gnames:
            errs.append('fit 武将不存在: %s' % name)
        for cat in ('pinned', 'inferred'):
            for it in f.get(cat, []):
                if it['tactic'] not in tnames:
                    errs.append('fit %s 战法不存在: %s' % (name, it['tactic']))

    seen = set()
    for g in guides:
        gid = g.get('id')
        if not gid:
            errs.append('guides 存在缺少 id 的条目: %s' % g.get('title'))
        elif gid in seen:
            errs.append('guides id 重复: %s' % gid)
        seen.add(gid)
        for k in ('title', 'category', 'summary', 'url', 'source'):
            if not g.get(k):
                errs.append('guides %s 缺少字段: %s' % (gid, k))
        if g.get('category') and g['category'] not in guide_cats:
            errs.append('guides %s 分类不在 categories: %s' % (gid, g['category']))
        if g.get('url') and not g['url'].startswith('https://'):
            errs.append('guides %s 链接不是 https: %s' % (gid, g['url']))

    cats = lineup_notes.get('categories') or []
    notes = lineup_notes.get('notes') or []
    if not cats:
        errs.append('lineup_notes 缺少 categories')
    nseen = set()
    for n in notes:
        nid = n.get('id')
        if not nid:
            errs.append('lineup_notes 存在缺少 id 的条目: %s' % n.get('title'))
        elif nid in nseen:
            errs.append('lineup_notes id 重复: %s' % nid)
        nseen.add(nid)
        for k in ('category', 'title', 'points'):
            if not n.get(k):
                errs.append('lineup_notes %s 缺少字段: %s' % (nid, k))
        if n.get('category') and cats and n['category'] not in cats:
            errs.append('lineup_notes %s 分类不在 categories: %s' % (nid, n['category']))
        if n.get('points') and (not isinstance(n['points'], list) or not all(isinstance(p, str) and p.strip() for p in n['points'])):
            errs.append('lineup_notes %s points 须为非空字符串数组' % nid)
        refs = n.get('refs')
        if not isinstance(refs, list) or not refs:
            errs.append('lineup_notes %s 缺少 refs' % nid)
            continue
        for ref in refs:
            if not isinstance(ref, str) or ':' not in ref:
                errs.append('lineup_notes %s ref 格式非法: %s' % (nid, ref))
                continue
            kind, val = ref.split(':', 1)
            if kind == 'mechanics' and val not in mech_ids:
                errs.append('lineup_notes %s ref 机制不存在: %s' % (nid, val))
            elif kind == 'guides' and val not in seen:
                errs.append('lineup_notes %s ref 攻略不存在: %s' % (nid, val))
            elif kind == 'tactics' and val not in tnames:
                errs.append('lineup_notes %s ref 战法不存在: %s' % (nid, val))
            elif kind not in ('mechanics', 'guides', 'tactics'):
                errs.append('lineup_notes %s ref 类型不支持: %s' % (nid, ref))

    for s in (equipment.get('specials') or []):
        if not isinstance(s, dict) or not s.get('name'):
            errs.append('equipment.specials 存在缺少 name 的条目')
    return errs


def validate_pvp(pvp, guides_obj):
    errs = []
    if not isinstance(pvp, dict):
        return ['pvp_lineups 顶层须为对象']
    if not pvp.get('updated_at'):
        errs.append('pvp_lineups 缺少 updated_at')
    if not pvp.get('note'):
        errs.append('pvp_lineups 缺少 note')
    guide_ids = {g.get('id') for g in (guides_obj.get('guides') or [])}
    srcs = pvp.get('sources')
    if not isinstance(srcs, list) or not srcs:
        errs.append('pvp_lineups 缺少 sources')
        srcs = []
    src_ids = set()
    for i, s in enumerate(srcs):
        tag = 'pvp_lineups.sources[%d]' % i
        if not isinstance(s, dict):
            errs.append('%s 须为对象' % tag)
            continue
        for k in ('guide_id', 'short', 'title', 'author', 'date', 'url'):
            if not isinstance(s.get(k), str) or not s.get(k).strip():
                errs.append('%s 缺少字段: %s' % (tag, k))
        gid = s.get('guide_id')
        if gid:
            if gid not in guide_ids:
                errs.append('%s guide_id 不存在于 guides: %s' % (tag, gid))
            if gid in src_ids:
                errs.append('%s guide_id 重复: %s' % (tag, gid))
            src_ids.add(gid)
        if s.get('url') and not str(s.get('url')).startswith('https://'):
            errs.append('%s url 不是 https: %s' % (tag, s.get('url')))
    lineups = pvp.get('lineups')
    if not isinstance(lineups, list) or not lineups:
        errs.append('pvp_lineups 缺少 lineups')
        lineups = []
    seen = set()
    for i, x in enumerate(lineups):
        if not isinstance(x, dict):
            errs.append('pvp_lineups.lineups[%d] 须为对象' % i)
            continue
        lid = x.get('id')
        if not isinstance(lid, str) or not lid.strip():
            errs.append('pvp_lineups.lineups[%d] 缺少 id' % i)
            continue
        tag = 'pvp_lineups %s' % lid
        if lid in seen:
            errs.append('pvp_lineups id 重复: %s' % lid)
        seen.add(lid)
        for k in ('name', 'style'):
            if not isinstance(x.get(k), str) or not x.get(k).strip():
                errs.append('%s 缺少字段: %s' % (tag, k))
        if 'aliases' in x and (not isinstance(x['aliases'], list) or any(not isinstance(a, str) or not a.strip() for a in x['aliases'])):
            errs.append('%s aliases 须为非空字符串数组' % tag)
        members = x.get('members')
        if not isinstance(members, list) or not (1 <= len(members) <= 3):
            errs.append('%s members 须为 1–3 人数组' % tag)
            members = []
        if any(not isinstance(m, str) or not m.strip() for m in members):
            errs.append('%s members 含空值或非字符串' % tag)
        if len(set(members)) != len(members):
            errs.append('%s members 有重复' % tag)
        if len(members) < 3:
            if x.get('incomplete') is not True:
                errs.append('%s 成员不足 3 人须标 incomplete: true' % tag)
        elif x.get('incomplete'):
            errs.append('%s 三人齐全不应标 incomplete' % tag)
        if x.get('main') is not None and x.get('main') not in members:
            errs.append('%s main 须在 members 内' % tag)
        for k, v in (x.get('tactics') or {}).items() if isinstance(x.get('tactics'), dict) else []:
            if k not in members:
                errs.append('%s tactics 的武将不在 members: %s' % (tag, k))
            if not isinstance(v, list) or not v or any(not isinstance(t, str) or not t.strip() for t in v):
                errs.append('%s tactics.%s 须为非空字符串数组' % (tag, k))
        if 'tactics' in x and x['tactics'] is not None and not isinstance(x['tactics'], dict):
            errs.append('%s tactics 须为对象或 null' % tag)
        for opt in ('troops', 'points'):
            v = x.get(opt)
            if v is None:
                continue
            if not isinstance(v, dict):
                errs.append('%s %s 须为对象或 null' % (tag, opt))
                continue
            for k, vv in v.items():
                if k not in members:
                    errs.append('%s %s 的武将不在 members: %s' % (tag, opt, k))
                if not isinstance(vv, str) or not vv.strip():
                    errs.append('%s %s.%s 须为非空字符串' % (tag, opt, k))
        for opt in ('main_note', 'positions', 'counters', 'notes', 'troop_cat'):
            if opt in x and x[opt] is not None and not isinstance(x[opt], str):
                errs.append('%s %s 须为字符串或 null' % (tag, opt))
        lsrc = x.get('sources')
        if not isinstance(lsrc, list) or not lsrc:
            errs.append('%s 缺少 sources' % tag)
            continue
        for s in lsrc:
            if not isinstance(s, dict):
                errs.append('%s sources 条目须为对象' % tag)
                continue
            if s.get('guide_id') not in src_ids:
                errs.append('%s sources 引用未声明的 guide_id: %s' % (tag, s.get('guide_id')))
            if not isinstance(s.get('original_name'), str) or not s.get('original_name').strip():
                errs.append('%s sources 缺少 original_name' % tag)
            r = s.get('rank')
            if r is not None and (not isinstance(r, int) or r <= 0):
                errs.append('%s sources rank 须为正整数或 null' % tag)
    return errs


def main():
    gens = load('generals.json')['generals']
    tacs = load('tactics.json')['tactics']
    troops = load('troops.json')['troops']
    glossary = load('glossary.json')['terms']
    mechanics = load('mechanics.json')['rules']
    equipment = load('equipment.json')
    fit = load('fit.json')
    guides = load('guides.json')
    lineup_notes = load('lineup_notes.json')
    pvp_lineups = load('pvp_lineups.json')

    errs = validate(gens, tacs, troops, fit, guides, mechanics, lineup_notes, equipment)
    errs += validate_pvp(pvp_lineups, guides)
    if errs:
        print('数据校验失败：')
        for e in errs:
            print(' -', e)
        sys.exit(1)

    # 工作台不内嵌图片：头像 / 战法 / 兵种全部用文字牌占位
    payload = {
        'generated_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
        'generals': gens,
        'tactics': tacs,
        'troops': troops,
        'glossary': glossary,
        'mechanics': mechanics,
        'guides': guides,
        'equipment': equipment,
        'fit': fit,
        'lineup_notes': lineup_notes,
        'pvp_lineups': pvp_lineups,
        'images': {},
    }

    with open(SRC, encoding='utf-8') as f:
        tpl = f.read()
    m_roles = re.search(r"const ROLES = \[(.*?)\];", tpl)
    tpl_roles = tuple(re.findall(r"'([^']+)'", m_roles.group(1))) if m_roles else ()
    if tpl_roles != RULE_ROLES:
        print('数据校验失败：')
        print(' - workbench.template ROLES 与 build.py RULE_ROLES 不一致: %s' % (tpl_roles,))
        sys.exit(1)
    embedded = json.dumps(payload, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    html = tpl.replace('/*__EMBED_DATA__*/', embedded)
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(html)

    print('OK -> %s' % OUT)
    print('  generals=%d tactics=%d troops=%d glossary=%d mechanics=%d guides=%d lineup_notes=%d specials=%d' % (
        len(gens), len(tacs), len(troops), len(glossary), len(mechanics), len(guides.get('guides', [])),
        len(lineup_notes.get('notes', [])), len(equipment.get('specials') or [])))
    pvps = pvp_lineups.get('lineups', [])
    print('  pvp_lineups=%d (complete=%d incomplete=%d) pvp_sources=%d' % (
        len(pvps), sum(1 for x in pvps if not x.get('incomplete')), sum(1 for x in pvps if x.get('incomplete')),
        len(pvp_lineups.get('sources', []))))
    print('  avatars / tactic images / troop images: 不内嵌（文字牌占位）')
    print('  size=%.1fKB' % (os.path.getsize(OUT) / 1024.0))


if __name__ == '__main__':
    main()
