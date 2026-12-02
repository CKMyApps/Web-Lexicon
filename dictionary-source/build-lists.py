import zipfile,re,unicodedata as u,json,pathlib,shutil,collections
p=pathlib.Path('.'); src=p/'dictionary-source'; src.mkdir(exist_ok=True)
for lang,archive in [('el','gr'),('en','en')]:
 z=zipfile.ZipFile('/mnt/data/dictionaries:dictionaries:'+archive+'.zip'); d=src/lang;d.mkdir(exist_ok=True)
 def read(s):return z.read(next(n for n in z.namelist() if not n.startswith('__MACOSX') and n.endswith(s)))
 if lang=='el':
  raw=read('index.dic.rtf').decode('ascii'); raw=raw[raw.index('828806'):];raw=raw.rstrip('}');raw=re.sub(r'\\uc0','',raw);raw=re.sub(r'\\u(-?\d+) ?',lambda m:chr(int(m[1])%65536),raw);raw=raw.replace('\\\n','\n');print('remaining escapes',raw.count('\\'),repr(raw[:100]),repr(raw[-100]));assert '\\' not in raw
 else:raw=read('index.dic').decode('utf-8-sig')
 aff=read('index.aff').decode('utf-8-sig');(d/'index.dic').write_text(raw);(d/'index.aff').write_text(aff);(d/'license.txt').write_bytes(read('license.txt'))
 rules=collections.defaultdict(list);cross=set();exclude=set();need=set()
 for line in aff.splitlines():
  a=line.split();
  if not a:continue
  if a[0] in ('ONLYINCOMPOUND','FORBIDDENWORD'):exclude.add(a[1]);continue
  if a[0] in ('NEEDAFFIX','PSEUDOROOT'):need.add(a[1]);continue
  if a[0] not in ('PFX','SFX'):continue
  if len(a)==4:
   if a[2]=='Y':cross.add(a[1]);continue
   continue
  kind,flag,strip,add,cond=a[:5];rules[flag].append((kind,'' if strip=='0' else strip,'' if add=='0' else add.split('/')[0],re.compile('^'+cond if kind=='PFX' else cond+'$')))
 def apply(w,r):
  k,s,a,rx=r
  if not rx.search(w):return None
  if k=='PFX' and w.startswith(s):return a+w[len(s):]
  if k=='SFX' and w.endswith(s):return (w[:-len(s)] if s else w)+a
 out=set();valid=re.compile('[Α-Ω]{2,15}' if lang=='el' else '[A-Z]{2,15}')
 def put(w):
  n=''.join(c for c in u.normalize('NFD',w) if not u.category(c).startswith('M')).upper()
  if valid.fullmatch(n):out.add(n)
 lines=raw.splitlines(); print(lang,'header',lines[0],'actual',len(lines)-1)
 for line in lines[1:]:
  if not line.strip():continue
  w,_,flags=line.strip().split()[0].partition('/')
  if w!=w.lower() or set(flags)&exclude:continue
  if not set(flags)&need:put(w)
  for f in flags:
   for r in rules[f]:
    v=apply(w,r)
    if v is None:continue
    put(v)
    if r[0]=='PFX' and f in cross:
     for sf in flags:
      if sf in cross:
       for sr in rules[sf]:
        if sr[0]=='SFX':
         vv=apply(v,sr)
         if vv:put(vv)
 print(lang,len(out));(p/f'words-{lang}.js').write_text('window.'+lang.upper()+'='+json.dumps(sorted(out),ensure_ascii=False,separators=(',',':'))+';\n');
 if lang=='el':shutil.copy('/usr/share/common-licenses/MPL-1.1',d/'MPL-1.1.txt')
