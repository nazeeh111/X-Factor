#!/usr/bin/env python3
"""Stage a frozen candidate payload without copying evaluator materials."""
import argparse,pathlib,shutil,json,hashlib
p=argparse.ArgumentParser();p.add_argument('--case',type=int,choices=[1,2],required=True);p.add_argument('--destination',required=True);p.add_argument('--phase',choices=['prior','correction'],default='correction');args=p.parse_args()
r=pathlib.Path(__file__).resolve().parent.parent
src=r/'sealed'/f'case_{args.case}';dst=pathlib.Path(args.destination).resolve();dst.mkdir(parents=True,exist_ok=True)
if any(dst.iterdir()):raise SystemExit('destination must be empty')
files=['task.md','prior_checkpoint.md','original_source.json','correction.json','response_schema.json'] if args.phase=='correction' else ['prior_task.md','prior_checkpoint.md','original_source.json']
manifest={}
for name in files:
 data=(src/name).read_bytes();(dst/('task.md' if name=='prior_task.md' else name)).write_bytes(data);manifest['task.md' if name=='prior_task.md' else name]=hashlib.sha256(data).hexdigest()
print(json.dumps({'case':args.case,'phase':args.phase,'staged_files':['task.md' if n=='prior_task.md' else n for n in files],'sha256':manifest},indent=2))
