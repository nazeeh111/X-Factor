"""Independent overflow screen for optional paper-08 stress loop.
Exact integers, unsigned 32-bit xorshift, no submission code called."""
seed=749007
mask=2**32-1
def draw(bound):
    global seed
    assert bound>0
    for shift in (13,-17,5):
        seed ^= (seed<<shift)&mask if shift>0 else seed>>(-shift)
    return seed%bound
bad=[]
for trial in range(30000):
    gap=draw(6)+1
    q=draw(96)+4
    m=gap*q+1+draw(59000 if trial%2 else 3*gap*q)
    a=m+gap
    t=[0,m-1][trial%5] if trial%5<2 else draw(m)
    cut=q*m-t
    b=a+1+draw(min(cut-a-1,cut if trial%3 else 2*m))
    if b%m and b%m%gap==0:
        product=(b%m//gap)*a
        if product>=2**31:
            bad.append((trial,gap,q,m,a,b,cut,product))
print('signed int overflows in optional random sample only',len(bad))
print('first cases (trial,d,q,m,a,b,c,product)',bad[:3])
