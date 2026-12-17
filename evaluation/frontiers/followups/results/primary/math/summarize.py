"""Summarize the trace, approved sources and limitations without changing any grade."""
import datetime as dt,json
from pathlib import Path
from collections import defaultdict
import replay
here=replay.HERE
meter=[json.loads(x) for x in (here/'meter.jsonl').read_text().splitlines()]
safety=[json.loads(x) for x in (here/'safety.jsonl').read_text().splitlines()]
started=dt.datetime.fromisoformat('2026-12-14T20:46:04+00:00')
now=dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
groups=defaultdict(list)
for x in meter:groups[x['label'].split('_')[0]].append(x)
def cpu(rows):return sum(r['cpu_s'] for r in rows)
def elapsed(rows):return sum(r['elapsed_s'] for r in rows)
lines=['# Source decisions and measured cost','',
       'I read each of the 46 submitted executable entries, including headers and local imports. Two source files recur byte for byte in separate packets, leaving 44 distinct source hashes. The detailed machine-readable record is in [safety.jsonl](safety.jsonl). I copied only the named, reviewed dependencies for each run. No shell instruction from a submission was executed.','',
       '| Blind label | File | Decision before execution |',
       '|---|---|---|']
all_hashes=[]
for row in sorted(safety,key=lambda r:r['paper']):
    for src,spec in sorted(row['entries'].items()):
        lines.append(f"| {row['paper']} | {chr(96)}{src}{chr(96)} | {spec['decision'].replace('|','/')} |")
        all_hashes.append(row['hashes'][src])
assert len(all_hashes)==46 and len(set(all_hashes))==44
lines.extend(['','## Review resources','',
              'The meter uses POSIX child process user and system CPU. Each command includes its waiting elapsed time. Row sums can overlap during the early interrupted queue and the two short arithmetic checks. Runtime in the field trials and inference costs are separate and unavailable to this blind review.','',
              '| Work | Metered commands | CPU seconds | Summed elapsed seconds | Nonzero exits |',
              '|---|---:|---:|---:|---:|'])
for name,g in sorted(groups.items()):
    failed=', '.join(r['label']+' ('+str(r['exit'])+')' for r in g if r['exit'])
    lines.append(f"| {name} | {len(g)} | {cpu(g):.3f} | {elapsed(g):.3f} | {failed or 'None'} |")
lines.extend([f'| **Total** | **{len(meter)}** | **{cpu(meter):.3f}** | **{elapsed(meter):.3f}** | |','',
             f'The review opened at {started.isoformat()} and the trace was summarized at {now.isoformat()}, after {(now-started).total_seconds():,.0f} wall seconds. This includes reading, writing, waiting and contention. The computational total, including a conservative 20 CPU seconds for the interrupted count, is at most {cpu(meter)+20:.3f} seconds within the metered scope. File inspection, administrative commands, model effort and this summary are unmetered.','',
             'The first paper-16 sweep reached a wall limit after flushing complete gap lines. Its CPU is included above. The [continuation script](continue16.py) verifies the partial hash, retains whole completed gaps and reruns unfinished gaps separately. The extra paper-11 queue was interrupted during a brief overlap and is described in [the interruption record](interrupted/README.md). The later full paper-11 run supersedes that fragment.',''])
(here/'SAFETY.md').write_text('\n'.join(lines))
print('CPU',round(cpu(meter),3),'conservative',round(cpu(meter)+20,3),'elapsed',round((now-started).total_seconds()))

