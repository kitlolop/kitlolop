"""python3 tools/build_html.py      -> index.html     (English, build/words.json)
python3 tools/build_html.py th   -> index_th.html  (Thai, build_th/words.json: trigger times in "T", Mitr for Thai glyphs)"""
import base64, json, pathlib, sys
th = sys.argv[1:] == ['th']
b64 = lambda p: base64.b64encode(pathlib.Path(p).read_bytes()).decode()
src = pathlib.Path('src/index.src.html').read_text()
words = json.load(open('build_th/words.json' if th else 'build/words.json'))
geo = pathlib.Path('build/geo.json').read_text()
out = src.replace('/*@WORDS@*/null', json.dumps(words, separators=(',', ':'), ensure_ascii=False)).replace('/*@GEO@*/null', geo).replace('/*@FONT@*/', b64('build/fredoka-latin.woff2'))
if th: out = out.replace('/*@FONT_TH@*/null', json.dumps({w: b64(f'build_th/mitr-thai-{w}.woff2') for w in ('600', '700')})).replace('<title>What if an incursion was real</title>', '<title>ถ้าอินเคอร์ชันเกิดขึ้นจริง</title>')
name = 'index_th.html' if th else 'index.html'
pathlib.Path(name).write_text(out); print(name, len(out))
