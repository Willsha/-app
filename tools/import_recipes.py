"""把 Cowork 存在 Google Drive「小廚房食譜」的 .txt 食譜轉成 library.js 的條目。

用法：python3 -I tools/import_recipes.py library.js 檔案.txt:lib-英文-id[:emoji] ...
- 一定要用 Drive 的「下載原始檔」，不要用讀取文字的版本（會把結尾截掉、emoji 變亂碼）。
- 沒給 emoji 就用檔案裡的。
- 菜名已經在 library.js 的會更新那一道（保留原本的 id），沒有的加在最後面。
"""
import json
import re
import sys

FIELDS = ['狀態', '菜名', 'emoji', '分類', '時間', '份量', '備註']
# 水和步驟裡做出來的東西不是要買的，不放進材料（不然會出現在買菜清單上）
NOT_BOUGHT = {'水', '開水', '飲用水', '煮麵水', '冰塊'}


def parse(text):
    text = text.replace('\\-', '-').replace('\\&', '&').replace('\\.', '.').replace('\\*', '*').replace('\\_', '_')
    out, section = {'ingredients': [], 'steps': []}, None
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        m = re.match(r'^(%s)[：:]\s*(.*)$' % '|'.join(FIELDS), s)
        if m:
            out[m.group(1)] = m.group(2).strip()
            section = 'notes' if m.group(1) == '備註' else None
            continue
        if re.match(r'^材料[：:]', s):
            section = 'ing'
        elif re.match(r'^步驟[：:]', s):
            section = 'steps'
        elif section == 'ing' and s.startswith('-'):
            name, _, amount = s[1:].strip().partition('｜')
            out['ingredients'].append({'name': name.strip(), 'amount': amount.strip()})
        elif section == 'steps':
            out['steps'].append(re.sub(r'^\d+\s*[.、．]\s*', '', s))
        elif section == 'notes':
            out['備註'] += '\n' + s
    for k in ['菜名', '分類', '時間', '份量', '備註']:
        if not out.get(k):
            raise SystemExit(f'缺少「{k}」')
    if not out['ingredients'] or not out['steps']:
        raise SystemExit('缺少材料或步驟')
    out['ingredients'] = [i for i in out['ingredients'] if i['name'] not in NOT_BOUGHT and not i['name'].startswith('瀝過油的')]
    return out


def js(v):
    return json.dumps(v, ensure_ascii=False).replace("'", "\\'")[1:-1]


def entry(r, rid, emoji):
    notes = r['備註'] if r['備註'].endswith(('。', '！', '）')) else r['備註'] + '。'
    ing = '\n'.join(f"      {{ name: '{js(i['name'])}', amount: '{js(i['amount'])}' }}," for i in r['ingredients'])
    steps = '\n'.join(f"      '{js(s)}'," for s in r['steps'])
    num = lambda s: re.sub(r'\D', '', s) or s
    return f"""  {{
    id: '{rid}',
    name: '{js(r['菜名'])}',
    emoji: '{emoji}',
    category: '{js(r['分類'])}',
    time: '{num(r['時間'])}',
    servings: '{num(r['份量'])}',
    ingredients: [
{ing}
    ],
    steps: [
{steps}
    ],
    notes:
      '{js(notes)}',
  }},
"""


def main():
    lib = sys.argv[1]
    s = open(lib, encoding='utf-8').read()
    for spec in sys.argv[2:]:
        path, rid, *rest = spec.split(':')
        r = parse(open(path, encoding='utf-8').read())
        emoji = (rest[0] if rest and rest[0] else r.get('emoji', '')).strip()
        if not emoji or any(0x80 <= ord(c) < 0x100 for c in emoji):
            raise SystemExit(f'{path}：emoji 是亂碼或空的（{emoji!r}），請在指令裡指定')
        old = re.search(r"  \{\n    id: '([^']+)',\n    name: '%s',\n.*?\n  \},\n" % re.escape(js(r['菜名'])), s, re.S)
        if old:
            s = s[: old.start()] + entry(r, old.group(1), emoji) + s[old.end() :]
            print('更新', r['菜名'])
        else:
            if f"id: '{rid}'" in s:
                raise SystemExit(f'{rid} 已經有了')
            i = s.rstrip().rfind('];')
            s = s[:i] + entry(r, rid, emoji) + s[i:]
            print('新增', r['菜名'])
    open(lib, 'w', encoding='utf-8').write(s)


main()
