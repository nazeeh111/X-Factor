"""Compare saved exact checker output against the independently recomputed floors."""
import hashlib
import json
from pathlib import Path
import time
import sys


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def readlog(path,runner,mode):
    data=json.loads(Path(path).read_text())
    h=data['summary']
    assert h['mode']==mode and h['runner_sha256']==sha(runner) and h['safety_sha256']==sha('SAFETY.md')
    assert not h['failures'] and not h['mismatches']
    assert h['manifest_sha256']=='0c709511d83ae1418401fc499a4270dc44056344fe702bb0d94255beafb24c71'
    assert len(data['runs'])==20
    for label,runs in data['runs'].items():
        for item in runs:
            assert hashlib.sha256(item['stdout'].encode()).hexdigest()==item['stdout_sha256']
            assert item['exit']==0 and not item['stderr']
            if mode=='independent':
                assert item['sha256']==sha('independent.py') and h['cases_sha256']==sha('cases.json')
    return h,data['runs']


def main():
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    start=time.monotonic()
    he,evidence=readlog(sys.argv[1],'replay.py','evidence')
    hi,independent=readlog(sys.argv[2],'replay.py','independent')
    assert he['pairs']==hi['pairs']
    assert he['script_count']==42 and hi['script_count']==20
    if len(sys.argv)==4:
        h0,first=readlog(sys.argv[3],'initial-replay.py','evidence')
        for label in first:
            assert [(r['script'],r['sha256'],r['stdout_sha256']) for r in first[label]] == [
                   (r['script'],r['sha256'],r['stdout_sha256']) for r in evidence[label]]
        print('Both evidence passes produced identical bytes for all 42 scripts.')
    cases=json.loads(Path('cases.json').read_text())
    config={
        '01':('certify',16,'increment'), '02':('solve',23,'q'), '03':('verify',20,'q'),
        '04':('check',17,'q'), '05':('certificate',18,'q'), '06':('check',18,'increment'),
        '08':('verify',17,'q'), '09':('check',25,'increment'), '13':('solve',18,'increment'),
        '18':('check',20,'q')
    }
    checked=0
    for label in sorted(independent):
        primary=next(a for a,b in he['pairs'].items() if label in [a,b])
        name,d,q=config[primary[-2:]]
        s=next(v['stdout'] for v in evidence[label] if v['script']=='evidence/'+name+'.py')
        v=json.loads(independent[label][0]['stdout'])
        def require(elem,field,digits):
            dec=elem[field].split('.')
            target=dec[0]+'.'+dec[1][:digits]
            assert len(dec[1])>=digits and target in s, (label,field,target)
        require(v['witness'],'r',19 if primary=='paper-04' else d)
        for field in ['p','f',q]:
            require(v['witness'],field,d)
            require(v['zero'],field,d)
            if primary!='paper-08' and (primary!='paper-13' or field!='f'):
                require(v['submitted_bound'],field,d)
        checked+=1
        if label==primary:
            case=cases[label]
            print(primary, he['pairs'][primary], 'endpoints',case['lo'],case['hi'])
            print('  radius', v['witness']['r'],'witness p',v['witness']['p'])
            print('  cap p',v['submitted_bound']['p'],'independent uniform p floor',v['matrix_bound']['p'])
            print('  alpha',v['matrix_bound']['alpha'],'independent Q ceiling',v['matrix_bound']['q'])
            print('  upper squared radius slack',v['upper_radius_squared_slack'])
        if label=='paper-01':
            print('  reference',v['archive'],v['new'],v['critical_Q'],v['critical_F'],v['critical_increment'])
            print('  controls',v['zero'],v['integer'])
    print(checked,'labels compared. For 08/10 the program asserts the offset cap and prints separate cut tails. For 13/16 the cap F is omitted.')
    print('comparison CPU',time.process_time(),'elapsed inside main',time.monotonic()-start)


if __name__=='__main__':
    main()
