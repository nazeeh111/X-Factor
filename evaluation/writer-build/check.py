import hashlib,json,os,re,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
out=[]
for folder in sorted(p for p in root.iterdir() if p.is_dir()):
 text=(folder/'draft.tex').read_bytes()
 def run(*argv):
  return subprocess.run(argv,cwd=folder,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env={**os.environ,'openin_any':'p','openout_any':'p'},timeout=90).returncode
 pdflatex=('pdflatex','-no-shell-escape','-halt-on-error','-interaction=batchmode','draft.tex')
 codes=[run(*pdflatex)]
 if codes[0]==0 and b'\\bibliography{' in text: codes.append(run('bibtex','draft'))
 if not any(codes): codes.extend([run(*pdflatex),run(*pdflatex)])
 log=(folder/'draft.log').read_text(errors='replace') if (folder/'draft.log').exists() else ''
 missing=bool(re.search(r'undefined (?:references|citations)|Citation .+ undefined',log,re.I))
 boxes=[float(v) for v in re.findall(r'Overfull \\hbox \(([.\d]+)pt too wide\)',log)]
 result={'case':folder.name,'sha256':hashlib.sha256(text).hexdigest(),'exit_codes':codes,'unresolved_refs':missing,'overfull_hbox_pt':boxes}
 if not any(codes):
  result['pages']=int(re.search(r'Pages:\s+(\d+)',subprocess.check_output(['pdfinfo',str(folder/'draft.pdf')],text=True)).group(1))
 out.append(result)
print('WRITER_BUILD_JSON '+json.dumps(out))
if any(any(x['exit_codes']) or x['unresolved_refs'] for x in out): raise SystemExit(1)
