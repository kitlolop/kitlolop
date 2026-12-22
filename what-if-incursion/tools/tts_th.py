"""Thai narration in ONE Gemini TTS request (free tier, few requests a day): python3 tools/tts_th.py [voice] [out.wav]
The key is never in this repo: the environment adds it to the x-goog-api-key header (network secret), or GEMINI_API_KEY holds it."""
import base64, json, os, pathlib, sys, urllib.error, urllib.request
voice = sys.argv[1] if len(sys.argv) > 1 else 'Charon'
out = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else f'build_th/vo_raw_{voice}.wav')
if out.exists(): sys.exit(f'{out} exists: pick another name, each take costs quota')
lines = [l.get('say', l['text']) for l in json.load(open('tools/script_th.json'))]
body = {'model': 'gemini-3.8-flash-tts',
        'input': [{'type': 'user_input', 'content': [{'type': 'text', 'text': '\n'.join(lines),
                   'annotations': [{'type': 'speech_metadata', 'style': 'calm, curious documentary storyteller, conversational, lightly brisk pace'}]}]}],
        'response_format': {'type': 'audio'}, 'generation_config': {'speech_config': [{'voice': voice}]}}
rq = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/interactions', json.dumps(body).encode(),
                            {'Content-Type': 'application/json', 'x-goog-api-key': os.environ.get('GEMINI_API_KEY', 'AIzaSyPLACEHOLDER0000000000000000000000')})
try: r = json.load(urllib.request.urlopen(rq, timeout=300))
except urllib.error.HTTPError as e: sys.exit(f'HTTP {e.code}: {e.read().decode()[:1500]}')
data = [c['data'] for s in r.get('steps', []) for c in s.get('content', []) if c.get('type') == 'audio' and c.get('data')]
if not data: sys.exit('no audio in the answer: ' + json.dumps(r)[:1500])
out.write_bytes(base64.b64decode(data[-1])); print(out, out.stat().st_size, 'bytes', r.get('usage'))
