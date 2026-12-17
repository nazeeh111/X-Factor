import datetime, subprocess, sys, resource, time
start = time.monotonic()
proc = subprocess.run(["stack+", "extra", "lean", *sys.argv[1:]])
usage = resource.getrusage(resource.RUSAGE_CHILDREN)
cpu = usage.ru_utime + usage.ru_stime
with open('checks.tsv', 'a') as file:
    print(datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'), f'{time.monotonic()-start:.3f}',f'{cpu:.3f}',proc.returncode,' '.join(sys.argv[1:]),sep='\t',file=file)
sys.exit(proc.returncode)
