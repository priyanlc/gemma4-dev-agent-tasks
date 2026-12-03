import json, random, re, os, sys
os.chdir('/workspace/gemma4/data/factory')
TEST = re.compile(r'(^|/)(tests?|testing)/|(^|/)test_[^/]*\.py$|_test\.py$|(^|/)conftest\.py$')
def core_lines(patch):
    n = 0; f = None
    for l in patch.splitlines():
        if l.startswith('+++ b/'): f = l[6:]
        elif f and f.endswith('.py') and not TEST.search(f) and (l.startswith('+') or l.startswith('-')) and not l.startswith(('+++', '---')): n += 1
    return n
random.seed(20261117)
for pool, k in (('iter1', 200), ('iter3', 200)):
    tasks = {json.loads(l)['instance_id']: json.loads(l) for l in open(f'{pool}/tasks.jsonl')}
    train = [l.strip() for l in open(f'{pool}/train_ids.txt') if l.strip()]
    stats = {'train': len(train), 'short_issue': 0, 'big_fix': 0, 'no_core': 0}
    keep = []; pilot = set(open(f"/workspace/gemma4/data/pilot-{pool}.txt").read().split())
    for t in train:
        if t in pilot: continue
        d = tasks[t]; c = core_lines(d['patch'])
        if len(d['problem_statement'] or '') < 150: stats['short_issue'] += 1; continue
        if c > 200: stats['big_fix'] += 1; continue
        if c == 0: stats['no_core'] += 1; continue
        keep.append(t)
    pick = sorted(random.sample(keep, min(k, len(keep))))
    open(f'/workspace/gemma4/data/full-{pool}.txt', 'w').write('\n'.join(pick) + '\n')
    print(pool, stats, 'eligible', len(keep), 'picked', len(pick))
