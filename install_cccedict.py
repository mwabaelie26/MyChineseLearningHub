#!/usr/bin/env python3
"""Install CC-CEDICT offline data and upgrade the word lookup popup."""
import gzip, json, re, urllib.request
from pathlib import Path

ROOT = Path.cwd()
ASSETS = ROOT / 'app' / 'src' / 'main' / 'assets'
SOURCE = 'https://www.mdbg.net/chinese/export/cedict/cedict_1_0_ts_utf-8_mdbg.txt.gz'
if not ASSETS.is_dir():
    raise SystemExit('Run this script from the MyChineseLearningHub project root.')

print('Downloading the latest CC-CEDICT database...')
request = urllib.request.Request(SOURCE, headers={'User-Agent': 'MyChineseLearningHub offline dictionary builder'})
with urllib.request.urlopen(request, timeout=120) as response:
    compressed = response.read()
print(f'Downloaded {len(compressed):,} bytes. Parsing entries...')
text = gzip.decompress(compressed).decode('utf-8')
pattern = re.compile(r'^([^\s]+)\s+([^\s]+)\s+\[([^\]]+)\]\s+/(.*)/$')
entries = {}
for line in text.splitlines():
    if not line or line.startswith('#'):
        continue
    match = pattern.match(line.strip())
    if not match:
        continue
    traditional, simplified, pinyin, definition_text = match.groups()
    meanings = [part.strip() for part in definition_text.split('/') if part.strip()]
    if not meanings:
        continue
    item = entries.setdefault(simplified, {
        'word': simplified, 'traditional': traditional,
        'pinyin': pinyin, 'meaning': '', 'meanings': []
    })
    if pinyin and pinyin not in item['pinyin'].split(' | '):
        item['pinyin'] = (item['pinyin'] + ' | ' + pinyin).strip(' |')
    for meaning in meanings:
        if meaning not in item['meanings']:
            item['meanings'].append(meaning)

# Preserve and prioritize the project's existing curated entries.
old_path = ASSETS / 'dictionary.json'
try:
    old_entries = json.loads(old_path.read_text(encoding='utf-8'))
except Exception:
    old_entries = []
for old in old_entries:
    if not isinstance(old, dict) or not old.get('word'):
        continue
    word = old['word']
    item = entries.setdefault(word, {
        'word': word, 'traditional': old.get('traditional', ''),
        'pinyin': old.get('pinyin', ''), 'meaning': '', 'meanings': []
    })
    if old.get('pinyin'):
        item['pinyin'] = old['pinyin']
    old_meanings = old.get('meanings') or [old.get('meaning', '')]
    for meaning in old_meanings:
        if meaning and meaning not in item['meanings']:
            item['meanings'].insert(0, meaning)

result = []
for item in entries.values():
    item['meaning'] = '; '.join(item['meanings'])
    result.append(item)
result.sort(key=lambda x: x['word'])
json_text = json.dumps(result, ensure_ascii=False, separators=(',', ':'))
(ASSETS / 'dictionary.json').write_text(json_text, encoding='utf-8')
(ASSETS / 'dictionary-data.js').write_text('window.DICTIONARY_DATA = ' + json_text + ';\n', encoding='utf-8')

# Safely replace only the lookup function; lessons, navigation and saved words remain intact.
app_path = ASSETS / 'app.js'
app = app_path.read_text(encoding='utf-8')
# Replace the old full-dictionary scan with a trie so lesson rendering stays responsive.
old_token_start = app.find('function tokenise(text){')
old_token_end = app.find('function dictMap()', old_token_start)
if old_token_start >= 0 and old_token_end >= 0:
    fast_tokeniser = '''function tokenise(text){if(!wordTrie){wordTrie={};for(const w of Object.keys(dictMap())){let n=wordTrie;for(const ch of w)n=n[ch]||(n[ch]={});n.$=w}}let out='';for(let i=0;i<text.length;){let ch=text[i];if(/[\u4e00-\u9fff]/.test(ch)){let n=wordTrie,j=i,best='';while(j<text.length&&n[text[j]]){n=n[text[j]];j++;if(n.$)best=n.$}if(!best){let pair=text.slice(i,i+2);best=/^[\u4e00-\u9fff]{2}$/.test(pair)?pair:ch}out+=`<span class=\"word\" data-word=\"${esc(best)}\">${esc(best)}</span>`;i+=best.length}else{out+=`<span class=\"punct\">${esc(ch)}</span>`;i++}}return out}\n'''
    app = app[:old_token_start] + fast_tokeniser + app[old_token_end:]
if 'let wordTrie=null;' not in app:
    app = app.replace('let lessons=[],dict=[],', 'let wordTrie=null;let lessons=[],dict=[],', 1)
app = app.replace('function addWord(w){let meaning=', 'function addWord(w){wordTrie=null;let meaning=', 1)
app = app.replace('function updateWord(w){let x=', 'function updateWord(w){wordTrie=null;let x=', 1)
start = app.find('function lookup(w){')
end = app.find('function closeLookup()', start)
if start < 0 or end < 0:
    raise SystemExit('Dictionary files were created, but app.js lookup function could not be located for popup upgrade.')
new_lookup = '''function lookup(w){let entry=dictMap()[w];if(entry){let defs=Array.isArray(entry.meanings)&&entry.meanings.length?entry.meanings:(entry.meaning||'').split(';').map(x=>x.trim()).filter(Boolean);$('modalBody').innerHTML=`<div class="lookupbig">${esc(w)}</div>${entry.traditional&&entry.traditional!==w?`<div class="mini">Traditional: ${esc(entry.traditional)}</div>`:''}<div class="pinyin">${esc(entry.pinyin||'Pinyin not available')}</div><div class="lookupmeaning"><ol class="definition-list">${defs.map(d=>`<li>${esc(d)}</li>`).join('')}</ol></div><div class="mini">CC-CEDICT · Offline dictionary</div><div class="cardactions"><button onclick="speakChinese('${esc(w)}')">🔊 Listen</button><button onclick="copyChinese('${esc(w)}')">Copy</button><button onclick="saveWord('${esc(w)}')">★ Favourite</button><button onclick="editWord('${esc(w)}')">Edit</button></div>`}else{$('modalBody').innerHTML=`<div class="lookupbig">${esc(w)}</div><div class="lookupmeaning">This word is not in your offline dictionary yet. Add an English meaning and it will be available next time, even without internet.</div><label class="mini">Pinyin (optional)</label><input id="newPinyin" class="field" placeholder="e.g. cí diǎn"><label class="mini">English meaning</label><textarea id="newMeaning" class="field" rows="3" placeholder="Enter English meaning"></textarea><button class="savebtn" onclick="addWord('${esc(w)}')">Save offline translation</button>`}$('modal').classList.add('show')}\n'''
helpers = '''function speakChinese(w){if(!('speechSynthesis' in window)){alert('Chinese text-to-speech is not available on this device.');return}let u=new SpeechSynthesisUtterance(w);u.lang='zh-CN';u.rate=0.85;let voices=speechSynthesis.getVoices();let voice=voices.find(v=>v.lang&&v.lang.toLowerCase().startsWith('zh'));if(voice)u.voice=voice;speechSynthesis.cancel();speechSynthesis.speak(u)}\nfunction copyChinese(w){if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(w).then(()=>alert('Copied: '+w)).catch(()=>copyFallback(w));}else copyFallback(w)}\nfunction copyFallback(w){let t=document.createElement('textarea');t.value=w;document.body.appendChild(t);t.select();try{document.execCommand('copy');alert('Copied: '+w)}catch(e){alert('Select and copy: '+w)}t.remove()}\n'''
app = app[:start] + new_lookup + helpers + app[end:]
app_path.write_text(app, encoding='utf-8')

# Add required attribution to README.
readme = ROOT / 'README.md'
if readme.exists():
    content = readme.read_text(encoding='utf-8')
    attribution = '\n\nDictionary data: CC-CEDICT, downloaded from MDBG (https://www.mdbg.net/chinese/dictionary?page=cc-cedict). Licensed under Creative Commons Attribution-ShareAlike 4.0 International (CC BY-SA 4.0).\n'
    if 'CC-CEDICT' not in content:
        readme.write_text(content + attribution, encoding='utf-8')

print(f'Success: {len(result):,} simplified headwords installed.')
print('Updated dictionary.json, dictionary-data.js and the lookup popup.')
print('Features: multiple definitions, pinyin, Listen (device Chinese voice), Copy and Favourite.')
print('Source: CC-CEDICT via MDBG; licence: CC BY-SA 4.0.')
