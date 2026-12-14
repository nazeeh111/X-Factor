"""Apply the residual search changes using only the Python standard library."""
from pathlib import Path
import hashlib
import re

old=Path('more/observed.hpp').read_text().splitlines(True)
patch=Path('more/search.patch').read_text().splitlines(True)
if patch[:2]!=['--- more/observed.hpp\n','+++ more/search.hpp\n']:
    raise ValueError('wrong input or target')
new=[]
pos=0
for row in patch[2:]:
    if row.startswith('@@'):
        header=re.match(r'@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@',row)
        if header is None:raise ValueError('invalid hunk header')
        offset=int(header[1])-1
        if offset<pos:raise ValueError('out-of-order hunk')
        new.extend(old[pos:offset])
        if len(new)!=int(header[2])-1:raise ValueError('inconsistent hunk position')
        pos=offset
    elif row.startswith('+'):
        new.append(row[1:])
    elif row.startswith((' ','-')):
        if old[pos]!=row[1:]:raise ValueError('patch context mismatch')
        if row[0]==' ':new.append(old[pos])
        pos+=1
    else:
        raise ValueError('invalid hunk contents')
text=''.join(new+old[pos:])
if hashlib.sha256(text.encode()).hexdigest()!='a411411f68d557bcbc449e014136b5386d7e91180456ad899ee8b2a576026935':
    raise ValueError('derived search source differs')
Path('more/search.hpp').write_text(text)
