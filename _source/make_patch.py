"""live 파일 → 새 파일 차이를 GitHub 웹 편집기(CodeMirror)에 적용할 수 있는 변경 목록으로 만듭니다.
usage: python3 make_patch.py BASE NEW OUT.js
OUT.js 는 브라우저(github.com 편집 화면)에서 그대로 실행하는 스크립트입니다.
적용 전 기존 내용, 적용 후 결과의 SHA-256을 확인해서 다르면 아무것도 바꾸지 않습니다."""
import difflib, hashlib, json, re, sys

base = open(sys.argv[1], encoding='utf-8').read()
new = open(sys.argv[2], encoding='utf-8').read()

def toks(s):
    return re.findall(r'[^>\n]*[>\n]|[^>\n]+$', s)

a, b = toks(base), toks(new)
assert ''.join(a) == base and ''.join(b) == new
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
pos_a = [0]
for t in a: pos_a.append(pos_a[-1] + len(t.encode('utf-16-le')) // 2)
ops, ins_len = [], 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal': continue
    ins = ''.join(b[j1:j2]); ins_len += len(ins)
    ops.append([pos_a[i1], pos_a[i2], ins])
sha = lambda s: hashlib.sha256(s.encode()).hexdigest()
js = ("(async()=>{const view=document.querySelector('.cm-content').cmTile.view;"
      "const h=async s=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s)))].map(x=>x.toString(16).padStart(2,'0')).join('');"
      f"const ops={json.dumps(ops, ensure_ascii=False)};"
      f"if(await h(view.state.doc.toString())!=='{sha(base)}')return 'BASE_MISMATCH';"
      "view.dispatch({changes:ops.map(o=>({from:o[0],to:o[1],insert:o[2]}))});"
      f"const ok=await h(view.state.doc.toString())==='{sha(new)}';return ok?'APPLIED '+ops.length+' changes':'RESULT_MISMATCH';}})()")
open(sys.argv[3], 'w', encoding='utf-8').write(js)
print('ops', len(ops), 'insert chars', ins_len, 'script KB', len(js.encode()) // 1024)
