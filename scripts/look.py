import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
PERSONAL = os.path.join(ROOT, "personal")

FILES = {
    "meta": ("meta.json", None, None),
    "generals": ("generals.json", "generals", ("name",)),
    "tactics": ("tactics.json", "tactics", ("name",)),
    "troops": ("troops.json", "troops", ("name",)),
    "glossary": ("glossary.json", "terms", ("term",)),
    "mechanics": ("mechanics.json", "rules", ("id", "title", "rule")),
    "equipment": ("equipment.json", "specials", ("name",)),
    "guides": ("guides.json", "guides", ("id", "title")),
    "lineup_notes": ("lineup_notes.json", "notes", ("id", "title", "category")),
    "pvp_lineups": ("pvp_lineups.json", "lineups", ("id", "name")),
    "fit": ("fit.json", None, None),
    "personal": ("personal.json", None, None),
}

USAGE = """用法: python scripts/look.py list
      python scripts/look.py <文件>[:筛选1,筛选2] [<文件>[:筛选1,筛选2] ...]

文件: meta generals tactics troops glossary mechanics equipment guides lineup_notes pvp_lineups fit personal
不给筛选时输出整份文件（personal 本地档只读）；给筛选时按名称/键精确匹配，未命中退化为子串匹配。
personal 用点路径取子项，如 personal:teams personal:roster.赵云。
示例: python scripts/look.py meta:data_convention,pending_user_screenshots generals:赵云,曹仁 fit:赵云
"""

_MISSING = object()


def _path(fn):
    return os.path.join(PERSONAL if fn.startswith("personal") else DATA, fn)


def load(fn):
    with open(_path(fn), encoding="utf-8") as f:
        return json.load(f)


def cmd_list():
    for name, (fn, container, fields) in FILES.items():
        if not os.path.exists(_path(fn)):
            print(name + ": (无此文件)")
            continue
        d = load(fn)
        if container:
            items = d.get(container, [])
            keys = [str(it.get(fields[0], "?")) for it in items]
            print(f"{name} ({len(items)}): " + ", ".join(keys))
        elif name == "fit":
            ks = list(d.get("generals", {}).keys())
            print(f"fit ({len(ks)}): " + ", ".join(ks))
        else:
            print(f"{name}: " + ", ".join(d.keys()))


def match_items(items, fields, queries):
    found, missing, seen = [], [], set()
    for q in queries:
        hits = [it for it in items if any(it.get(f) == q for f in fields)]
        if not hits:
            hits = [it for it in items if any(isinstance(it.get(f), str) and q in it.get(f) for f in fields)]
        if not hits:
            missing.append(q)
            continue
        for h in hits:
            if id(h) not in seen:
                seen.add(id(h))
                found.append(h)
    return found, missing


def select_dict(d, queries):
    out, missing = {}, []
    for q in queries:
        if q in d:
            out[q] = d[q]
            continue
        keys = [k for k in d if q in str(k)]
        if keys:
            for k in keys:
                out[k] = d[k]
        else:
            missing.append(q)
    return out, missing


def walk(d, path):
    cur = d
    for part in path.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return _MISSING
    return cur


def select_personal(d, queries):
    out, missing = {}, []
    roster = d.get("roster", {}) if isinstance(d.get("roster", {}), dict) else {}
    for q in queries:
        v = walk(d, q)
        if v is not _MISSING:
            out[q] = v
        elif q in roster:
            out[q] = roster[q]
        else:
            keys = [k for k in d if q in str(k)] + [k for k in roster if q in str(k)]
            if keys:
                for k in keys:
                    out[k] = d[k] if k in d else roster[k]
            else:
                missing.append(q)
    return out, missing


def main(argv):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    if not argv or argv[0] in ("-h", "--help"):
        print(USAGE, end="")
        return 0
    if argv[0] == "list":
        cmd_list()
        return 0

    rc = 0
    for spec in argv:
        name, _, sel = spec.partition(":")
        if name not in FILES:
            print(f"未知文件: {name}（可用: {' '.join(FILES)}）", file=sys.stderr)
            rc = 1
            continue
        fn, container, fields = FILES[name]
        if not os.path.exists(_path(fn)):
            print(f"=== {name}: 本地文件不存在，跳过 ===")
            rc = 1
            continue
        d = load(fn)
        stamp = d.get("updated_at") if isinstance(d, dict) else None
        hdr = f"=== {name}" + (f" (updated_at {stamp})" if stamp else "")
        queries = [q.strip() for q in sel.split(",") if q.strip()]
        missing = []

        if container and queries:
            found, missing = match_items(d.get(container, []), fields, queries)
            print(f"{hdr} · {len(found)} 条 ===")
            print(json.dumps(found, ensure_ascii=False, indent=1))
        elif name == "fit" and queries:
            out, missing = select_dict(d.get("generals", {}), queries)
            print(f"{hdr} · 键 {', '.join(out) or '无'} ===")
            print(json.dumps(out, ensure_ascii=False, indent=1))
        elif name == "meta" and queries:
            out, missing = select_dict(d, queries)
            print(f"{hdr} · 键 {', '.join(out) or '无'} ===")
            print(json.dumps(out, ensure_ascii=False, indent=1))
        elif name == "personal" and queries:
            out, missing = select_personal(d, queries)
            print(f"{hdr} · 键 {', '.join(out) or '无'} ===")
            print(json.dumps(out, ensure_ascii=False, indent=1))
        else:
            print(hdr + " ===")
            print(json.dumps(d, ensure_ascii=False, indent=1))

        for m in missing:
            print(f"未命中: {name}:{m}", file=sys.stderr)
            rc = 1
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
