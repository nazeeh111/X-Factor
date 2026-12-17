from replay import *
for f in DIGESTS:check(f)
print('Verified all',len(DIGESTS),'files')
for n in (sys.argv[1:] or sorted(sources)):
    one(n)
print('Children',resource.getrusage(resource.RUSAGE_CHILDREN))
