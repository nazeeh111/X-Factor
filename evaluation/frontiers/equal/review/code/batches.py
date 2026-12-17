"""Partition the accepted masks by order, edge count and search family."""
from pathlib import Path
from collections import defaultdict
from hashlib import sha256
import struct,sys

output=Path('batch')
output.mkdir()
side=[sum(1<<x for x in range(128) if x&(1<<j)) for j in range(7)]
def require(value,message):
    if not value:raise ValueError(message)
def records(path):
    with path.open('rb') as stream:
        count=struct.unpack('=Q',stream.read(8))[0]
        for i in range(count):
            mask=stream.read(16)
            require(len(mask)==16,'short file '+path.name)
            yield mask
        require(stream.read(1)==b'','trailing input '+path.name)
def read(path,order,family,low,high):
    inputs=Path(path)
    count=0
    groups=defaultdict(list)
    for raw in records(inputs):
        a=int.from_bytes(raw,sys.byteorder)
        require(a.bit_count()==order,'wrong input order')
        e=sum((a&s&(a<<(1<<j))).bit_count() for j,s in enumerate(side))
        require(low<=e<=high,'out-of-range edge count')
        groups[e].append(raw)
        count+=1
    for e,group in sorted(groups.items()):
        require(len(group)==len(set(group)),'repeated input')
        name=output/f'{family}{e}.bin'
        data=struct.pack('=Q',len(group))+b''.join(group)
        with name.open('xb') as stream:stream.write(data)
        print(f'{name} order={order} edges={e} size={len(group)} sha256={sha256(data).hexdigest()}')
    print(f'Read {count} from {path}')
    return count
x=read('accepted55.bin',55,'x',44,54)
y=read('accepted56.bin',56,'y',43,43)
z=read('first56-other.bin',56,'y',44,55)
r=read('first56-regular.bin',56,'r',48,55)
a=set(records(Path('first56-regular.bin')))
b=set(records(Path('first56-other.bin')))
require(not (a&b),'repeated first mask')
print(f'Class sizes 55={x} low56={y} general56={z} regular56={r} overall={x+y+z+r}')
