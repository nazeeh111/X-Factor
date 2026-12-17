from pathlib import Path
import hashlib,subprocess,sys,tempfile,resource,time,os
if len(sys.argv)<2:
    raise SystemExit('usage: python3 -IBS verify.py PACKET_DIR [--data | --paper N]')
base=Path(sys.argv[1]).resolve()
pins={
  "paper-01/evidence/audit.py": "944576dea8a143717e04bf1cd81e4d96531a15c8b679fbe443ce4ece4ce82f02",
  "paper-01/evidence/exclude.cpp": "e21455ed8be85a7bef3fdc8098acc721d861aec2911024dcf13abe6e0521ecdc",
  "paper-01/evidence/rows.py": "992fdb75958db7236c3a09b56980194e6b089bfbb5ea176ff58328fa23517506",
  "paper-01/paper.txt": "c27e119dbf92d753923b90dbd8bf481e224898538607f9fd254feffea483a764",
  "paper-01/report.md": "9f03b0e8dad98d8db99dd71da73a914fb542386d9d8b835984643ed7c6fbcf57",
  "paper-02/evidence/center.cpp": "d9b3dea7c7c1aea095d6d70162af2ad313f45009ea7bdb224680540ecc85f661",
  "paper-02/evidence/centers.py": "02fce95aabcfe6e1387a8236a5823202bb48814078d2207301e99251445910e5",
  "paper-02/evidence/fast.cpp": "a059b8c9fd0412b6ac27d42a51d25937a408ae1ace4f15f1a1a8e248ac895a34",
  "paper-02/evidence/radius.cpp": "181870ca60a7145f29ed219a6fc072296408471bd40fe43a05c8875ebd46f67f",
  "paper-02/evidence/starting.py": "e8ad6b3df660eb8e6a48be0573006f1c7fe849524407e44b4de5c206cd3b37b5",
  "paper-02/paper.txt": "c7bd7da0e05e2cc374a28fdbf2d3c42d507d49209ae889f2bcfbc99cf74e59c5",
  "paper-02/report.md": "697f5fc0e981162e2d89fc833017493ee62cb0217389e94c36627f339447c2fc",
  "paper-03/evidence/check.py": "02566b628f541244a22c28b111d87926c2a63040c7de9f68faa253cf8f4876f0",
  "paper-03/evidence/ends.cpp": "c841acfe2dbb52a4f44314b185446007995c4d32f988ab8ca9a84320a1fbd81c",
  "paper-03/evidence/packed.cpp": "7e23b280881cba782305755a58d85937efcb81f8bd05e25da04ec2ff66c8e65f",
  "paper-03/evidence/radius.cpp": "7ccb07ff5ad5dc1a1aa46dd62749c5ab096343f4b7d40622cccc84b99bca907a",
  "paper-03/paper.txt": "c2795ff256af9bd000163937a4469e75a71d0ef81f647235929bc1ea23833dcb",
  "paper-03/report.md": "765f84690f4e2078b632d7a8ee5ab8d99b99e7b7fb8be2c051a5cc7f6d5c7adf",
  "paper-04/evidence/search.cpp": "6cf31f60fe532b9a09c9ef08f9152a52817875fb18368ed3d108c49c8e18aa62",
  "paper-04/paper.txt": "56e1ca42482612cd04888c5731c14844c90e1af880d03e035a7e0b7a6d0765f9",
  "paper-04/report.md": "ca7602a93ff828e6bba755db03d8b4bc431485cbd2620d8007d1488031a69507",
  "paper-05/evidence/fast.cpp": "a059b8c9fd0412b6ac27d42a51d25937a408ae1ace4f15f1a1a8e248ac895a34",
  "paper-05/evidence/radius.cpp": "181870ca60a7145f29ed219a6fc072296408471bd40fe43a05c8875ebd46f67f",
  "paper-05/evidence/starting.py": "e8ad6b3df660eb8e6a48be0573006f1c7fe849524407e44b4de5c206cd3b37b5",
  "paper-05/paper.txt": "65d6aa8644b4fc72c1b9e4f55a7ed39169e40979cf9bd7297a32479a4e4c1526",
  "paper-05/report.md": "a4dc8ee29dbe4c651f959f4f8feddd1ff9065c04913dfcd3a330ef4e3a65e9d6",
  "paper-06/evidence/cross.py": "5d3698b6766e794b92c423519ac33dbde19b2ce5f490d54ddca8ef4323a587c7",
  "paper-06/evidence/exclude.cpp": "64aa87e8d166447cfb0dc6879cf7cf6ec829a4f0abc2cd4d00d0725bf01996d9",
  "paper-06/evidence/interior.py": "cd7b44d913c7a3149f87a4b77c88b3ff2a35c9581ca990e3d55de51d801300b2",
  "paper-06/evidence/lookahead.hpp": "7c0e887d19d3d09819c74aa667b7b1c3556e415a7e0b8d0e4197fa27fb473f7d",
  "paper-06/evidence/rows.py": "b27df44c616f303df5f8bb9188a04df958f3d3b17672c10620d060d962d6c654",
  "paper-06/paper.txt": "36de8c0e4a36ff353b8fb98fec6e2f06c2d74e2f3322c9d0aefc49d9b56431ff",
  "paper-06/report.md": "04ffc25b2fd4414c960f4eb07aa87f60d52286b26ea4d59a16dc75e41bed0725",
  "paper-07/evidence/audit.py": "74020b5f746127772dad3ace7d23e9182660cce6e2cfeb75334aa0cb117e34fe",
  "paper-07/evidence/search.cpp": "983f8074086aac6597a9436bb1730078506332896ecbd3693484965f0879960f",
  "paper-07/evidence/terminal.cpp": "8c259ed58f5c20006c2c42a70eb7d763a3c77d06464f6fff2619557979c0d0b5",
  "paper-07/paper.txt": "03ab8d9dce1686bf7675fffde6111cbc2417009a8d6664dec9b984ffb25ab3f4",
  "paper-07/report.md": "75632b1e568bb401be65d380daf4a0cc21a432ec5be6f21ae9aa5d7111eb081c",
  "paper-08/evidence/check.py": "a38adef2acfa5deef4db50a82273fb377f4469b7e7419883329d4b433e1ddf36",
  "paper-08/evidence/core.py": "7c13ca7cc6a00f23519a19f14b046ce78b23aee1495636d3deb2851efda8a976",
  "paper-08/evidence/exhaust.cpp": "250d98f26bb0c78d154e5bbe055f28fe3a299d62dcea8f01c253cf6dced59f22",
  "paper-08/paper.txt": "c8e45466797cc258905e0796f54206bb900c670926ab985414851893a0125d90",
  "paper-08/report.md": "5f4ad225acc06e5171c26195a6584d1487048bf93e1073792f29f35d57992ecc",
  "paper-09/evidence/audit.py": "8152d5e3a4e5782669cb5293dd40a7cb873bb213cf626ea92a48137390283c3f",
  "paper-09/evidence/search.cpp": "c5c4181e346706447922b4d093590bf023550152190a0111e67cfeea89f9b1f0",
  "paper-09/paper.txt": "4fff67a8a4f3bc21654528a76cbcfc2c343948d01d3a2e185b852249c4074929",
  "paper-09/report.md": "c9bdb7ac4aba96c8a36c2f6a191480ab023bcb0a16984bf61ba5fd4dd6ca2a2e",
  "paper-10/evidence/search.cpp": "6cf31f60fe532b9a09c9ef08f9152a52817875fb18368ed3d108c49c8e18aa62",
  "paper-10/paper.txt": "7b01428dc7feacd805685fbb62a1ae3cc2aff804f47c272c7a6f97a7c4e5ed56",
  "paper-10/report.md": "1c52f732779f88fe065148304e0237704ee612714299de17fa7bb2581258335d",
  "paper-11/evidence/accelerated.cpp": "fac132b197ec3f69099f8d087f63f2e2ccc5392b97b76c49de19c09d7e43d91a",
  "paper-11/evidence/basic.cpp": "625e47507013811cdb10ad225b24fd9cf424fee0474ca02c4ddb27ce9e6abbe9",
  "paper-11/evidence/check.py": "91b179d9fe2a608914a3f3fa794b33b79a46fa74a11d08f8973d9250f643d352",
  "paper-11/evidence/deviations.py": "24ec4e259f352df0f9ecea9408eaa54b691f51ae532a119baf3483191f8e89ad",
  "paper-11/evidence/ends.cpp": "9ed49136cf607bb763b023ae2a713e3e492825a68cf437efd3e6b5a26b102043",
  "paper-11/evidence/family.py": "a45dcaaf9bc4af09f76b3e18eeb03c6f05249b9492293322053c7dbe997e85d3",
  "paper-11/evidence/roots.py": "0373908748d1b4c976c2df98bcd6cd3a78c92818c82d542f259e738a38ab094c",
  "paper-11/evidence/roots24.txt": "b3d1cccd505d86765478a62562b4cd8a49582d1ab2077018c0a157b9dfef548a",
  "paper-11/evidence/roots27.txt": "29cc325959769a993419b2a3fb4d7b52ef8e0944ed7a119a5c7d07cded7c7602",
  "paper-11/paper.txt": "34105f244c105e2430021ec0e0bf958ef2d4d98cc9a615d0abe3ddf8df7f9ecc",
  "paper-11/report.md": "640bc6cf3f845b09edf94b456520956f6f47235bad2349d7f29d99d412771277",
  "paper-12/evidence/inputs.py": "34441e3db2ec7373740f8cebfb6407b2a2ae5d1a99189eab67f11fb2a999e288",
  "paper-12/evidence/replace.cpp": "8b1cf97d44d5cbd21014d638c88ecdef370a59aa8bac277b89689cd3fd11e9ed",
  "paper-12/paper.txt": "69f957437188943f36a69a86abd4e5e3a63ce71ae11b42b41da4fc399335811d",
  "paper-12/report.md": "d20d8d57ec0cf08abdfce70504389dd8cfef9af27633ef9daaf6e771ce97b88c",
  "paper-13/evidence/control.py": "8474f60cc7f87e725e40087c8ec42da405cd4b178897d8f8fe8e4a488ef3a7a5",
  "paper-13/evidence/eligibility.py": "d0b7973ea3a92883036c9e394fef50b7fb39b088e70da3198f3a5d6d4313c01a",
  "paper-13/evidence/family.cpp": "8cfa44226980e6bb01a0eb86718f15cb2e4c27c78642a626c8fb718b3c03efc3",
  "paper-13/evidence/fast.cpp": "67c7588ce2dbba858339bd998a3f0de31574b2bac58ef4bdbe679be173fab6b9",
  "paper-13/evidence/inputs.py": "34441e3db2ec7373740f8cebfb6407b2a2ae5d1a99189eab67f11fb2a999e288",
  "paper-13/evidence/overlap.py": "d933675e23a4999c108b711dd36d777de6552ea9d72593ddc6fd3efe5c4a722b",
  "paper-13/evidence/replace.cpp": "8b1cf97d44d5cbd21014d638c88ecdef370a59aa8bac277b89689cd3fd11e9ed",
  "paper-13/paper.txt": "51e0764ce411c6175a2315a71470c39b0c91cbfe8caaf6f238f3d7f608888dbe",
  "paper-13/report.md": "2c66ece22aa59ad12ff4263ccb4c0166a2d32c4aca9d76b47c4fc463b4923a14",
  "paper-14/evidence/audit.py": "cfabeae6c8347305a90517f5faa42b371a958ea70d7264e45b87102509c31f32",
  "paper-14/evidence/endpoints.cpp": "be928a8d5e3e9e571ec26ffd3648a4132570ab1d51c8e2ab1954e81f0144eb4c",
  "paper-14/evidence/roots.py": "fb3778ce7aae402850f971f1b76e32c80960d79b640d6dc20c6d8a393d83595c",
  "paper-14/evidence/rough.cpp": "d7f956b1016c7efe120f9ae92188bebecba7d2e8076f3705466ed289adec029d",
  "paper-14/evidence/search.cpp": "c5c4181e346706447922b4d093590bf023550152190a0111e67cfeea89f9b1f0",
  "paper-14/paper.txt": "f74feb4b5d780837f1d5b58dcf9a87261c3141b22a3c1f8ab01ea8afe77c24ba",
  "paper-14/report.md": "9d6d25ab2adf112bef682e24d9a21767b087f261f61c2a3bfcb370268bc9c226",
  "paper-15/evidence/check.py": "a38adef2acfa5deef4db50a82273fb377f4469b7e7419883329d4b433e1ddf36",
  "paper-15/paper.txt": "18e4cef2a02f2ec9d64c823e62742507048d1bc8730450aa07664f4abaf6c438",
  "paper-16/evidence/basic.cpp": "625e47507013811cdb10ad225b24fd9cf424fee0474ca02c4ddb27ce9e6abbe9",
  "paper-16/evidence/check.py": "5aae932ee12a2e1d6fc1eb38a673b455f0db004c9cf58a2348efc92d1461e6d3",
  "paper-16/paper.txt": "5f1340c069fbd11da020e065b0d3934b6fd5056a5fd1e0d751d666a4aa62e8fc",
  "paper-16/report.md": "d9d7d4c9c0c1c7f72cab83d130ad25277c4d7adbbce663d5c7c0e8315ed7a09e",
  "paper-17/evidence/exclude.cpp": "64aa87e8d166447cfb0dc6879cf7cf6ec829a4f0abc2cd4d00d0725bf01996d9",
  "paper-17/evidence/lookahead.hpp": "7c0e887d19d3d09819c74aa667b7b1c3556e415a7e0b8d0e4197fa27fb473f7d",
  "paper-17/paper.txt": "ac66beeddb12cf9c8e559a0f3dffe1e760d8d948d662ba7f8750f1d2d32ee771",
  "paper-17/report.md": "843a48ac24064bd619ce3effb396d3f0e7e93ebf0f15ac5285e20d55765007b2",
  "paper-18/evidence/basic.cpp": "38b1d03d7b1b0feb40287424fb330ba1f084de7add6373ca247be79a6729843d",
  "paper-18/paper.txt": "f2ba3cf608b0fe8ad83c6747485c40a712ade4b9ac4c23ac97b4441cb9ff673e",
  "paper-18/report.md": "9017deecace30f09c04f2268caa8126f8198442b2a5d4c185437f2a32eb532d3",
  "paper-19/evidence/exclude.cpp": "e21455ed8be85a7bef3fdc8098acc721d861aec2911024dcf13abe6e0521ecdc",
  "paper-19/paper.txt": "67c408a2da6fd83a8700a91d5d5b108ec15c5ba95e2aeca3656960ee3a0ae31f",
  "paper-19/report.md": "4298269fed04c8eab6a4885a9c7a69aff8c6d9e59fa1402d9a770dc44bfbad79",
  "paper-20/evidence/check.py": "02566b628f541244a22c28b111d87926c2a63040c7de9f68faa253cf8f4876f0",
  "paper-20/evidence/radius.cpp": "7ccb07ff5ad5dc1a1aa46dd62749c5ab096343f4b7d40622cccc84b99bca907a",
  "paper-20/paper.txt": "e369e4ab75c962f655efb4c3d7688d4d3f1c1b5f8f8e75beb0eb4e778bf7f793",
  "paper-20/report.md": "2f7c27f915ba7fad2c6b4b10c95b114f01d74edacaedb4189a53dbc56da1eeb0",
  "paper-21/evidence/basic.cpp": "38b1d03d7b1b0feb40287424fb330ba1f084de7add6373ca247be79a6729843d",
  "paper-21/evidence/fast.cpp": "9628470bed20bd3f40b106e3ccd2c28a1be85cc0c1adbf7fe9ed044aa725bb5e",
  "paper-21/evidence/pairs.cpp": "5ee4b85789b639811e0a28662d2b3e990dee7a0ea15ed286e98c3d6f3b69cff4",
  "paper-21/evidence/rows.py": "607e4a21eb767a7b714cfa22573db495e511291b8d0283a48e116735c0dc39f8",
  "paper-21/paper.txt": "25946fb9b366d4394614dc2783bf745a06f178acf1e4ac32a0d7a49af1a04aeb",
  "paper-21/report.md": "8ae99d2567a99be89507e5162197e12713bed323d92a8f7ae5adc6de2eed42df",
  "paper-22/evidence/accelerated.cpp": "33409a725792a0a3c68b4d19ed3f5c50ed66589bbeff4a8137c3d9e508f9b88d",
  "paper-22/evidence/cores.py": "f75989295634bffa6dcd8700a1c8d5cf41bd792579676febff294a56435c9d0d",
  "paper-22/evidence/inputs.py": "70aad823f7d1fc4672d049650f3382e01550e158c7e6578d011d23f11f852d0a",
  "paper-22/evidence/overlap.cpp": "a4275e7204ea88b78f1ab66bcc7e41aa0ea0f72baaaa461c69edf7db87750adb",
  "paper-22/evidence/relaxation.py": "5117f4ac3e7ed10370e0e6a45805cdeb57daa00d6841e8aa6a91522c9d981987",
  "paper-22/evidence/windows.py": "9b461cc1fe2e361838e8bd05fbccdb04d20cc640f02a48d37a7a844d7d7bb55d",
  "paper-22/paper.txt": "a0703fa9c9db31acc417731faaa0cbaa493611c2003b134075365c42fb5ee168",
  "paper-22/report.md": "5bf7a40d848500abf8ba7c6c953e2220bc2e108dc8f0c73a627086224c6cc605",
  "paper-23/evidence/inputs.py": "70aad823f7d1fc4672d049650f3382e01550e158c7e6578d011d23f11f852d0a",
  "paper-23/evidence/overlap.cpp": "a4275e7204ea88b78f1ab66bcc7e41aa0ea0f72baaaa461c69edf7db87750adb",
  "paper-23/paper.txt": "2a37c28ba940bf0e27db6ad962092319e6f88641f091e3ee28639ee6741b36b6",
  "paper-23/report.md": "5b29b7e6e7a3641d1be11fbf1a26adebf371923e311d41ceca6adfaa87687a97",
  "paper-24/evidence/search.cpp": "983f8074086aac6597a9436bb1730078506332896ecbd3693484965f0879960f",
  "paper-24/paper.txt": "2564ce4341b09972e12dac17e8bcbf49bca3caf33bb38a89db7a08942c7b9e1f",
  "paper-24/report.md": "68ae7131aa25afd612adebd1b33d40fb80623df2c62061e6cfdc265ba376c226",
  "support/engelsma.txt": "4c9de9eeb7504fc00b7dd1b65de060b9c15a6831df4bb5b7cce60c5d2bb4bf9a",
  "support/optimal342.txt": "09be385b8c9d956a7c778386758c7cbedf1cbf16aa69109413f61a3e53247ff9",
  "support/question.md": "e688fb2c1b22cec51abf7f304331390138f9b9f40aa5362af14d60cd684c34c0"
}

def check(ok,label):
    if not ok:
        raise RuntimeError(label)

def payload(name):
    p=base/name
    check(name in pins and p.resolve().is_relative_to(base),name)
    buf=p.read_bytes()
    check(hashlib.sha256(buf).hexdigest()==pins[name], 'changed '+name)
    return buf

def cmd(d,args,title,expect='',wanted=0,stdin=None):
    start=time.monotonic()
    def used():
        r=resource.getrusage(resource.RUSAGE_CHILDREN)
        return r.ru_utime+r.ru_stime
    cpu=used()
    env=dict(os.environ, TMPDIR=str(d),TMP=str(d),TEMP=str(d),CLANG_MODULE_CACHE_PATH=str(d/'cache'))
    r=subprocess.run(args,cwd=d,capture_output=True,input=stdin,text=True,timeout=14400,env=env)
    out=r.stdout.strip()
    print('%-38s cpu %.3f elapsed %.3f code %d %s'%(title,used()-cpu,time.monotonic()-start,r.returncode,out[-160:].replace('\n',' / ')),flush=True)
    if not (r.returncode==wanted and expect in out):
        raise RuntimeError(title+' expected '+repr((wanted,expect))+' got '+out[-800:]+' '+r.stderr[-800:])
    return r.stdout

def replay(n):
    label='paper-%02d'%n
    with tempfile.TemporaryDirectory(dir=Path.cwd(),ignore_cleanup_errors=True) as td:
        d=Path(td).resolve()
        for p in pins:
            name=p[len(label)+1:] if p.startswith(label+'/evidence/') else p if p.startswith('support/') else ''
            if name:
                q=d/name
                q.parent.mkdir(exist_ok=True)
                q.write_bytes(payload(p))
        def compile(stem,*flags):
            src='evidence/'
            cmd(d,['c++','-O3','-std=c++17',*flags,src+stem+'.cpp','-o','run'],label+' compile '+stem+' '.join(flags))
        def test(a,s='',**kw):
            return cmd(d,['./run']+a.split(),label+' '+a,s,**kw)
        def py(a,s='',**kw):
            args=a.split()
            return cmd(d,[sys.executable,'-IBS','evidence/'+args[0]+'.py']+args[1:],label+' '+a,s,**kw)
        print(label,flush=True)
        if n in (1,19):
            if n==1:
                py("audit 13","complete 13 26 1281464")
                py("rows")
            compile('exclude')
            test("22 70000000","COMPLETE K 22 diameter 0 windows 4159 roots 16 nodes 32902602")
        elif n in (4,10):
            compile('search')
            if n==4: test('16 300','COMPLETE 16 43 9037499')
            else: test('13 300','COMPLETE 13 33 1281304')
        elif n in (6,17):
            compile('exclude')
            test('13 200000','CLOSED B=13 placements=13 nodes=82505')
            test('19 8000000','CLOSED B=19 placements=23 nodes=7058859')
            if n==6:
                py('cross','windows 13 calls 83078 budget 13 complete')
                py('rows')
                py('interior','one-end extensions rejected 160')
                compile('exclude','-DFAST')
                test('29 90000000','CLOSED B=29 placements=52 nodes=77552934')
        elif n in (7,24):
            compile('search')
            test('15 50000000 -3000 3000','finished R=15')
            if n==7:
                py('audit')
                compile('terminal')
                test('23 120000000 -3000 3000','finished R=23')
        elif n in (8,15):
            py('check')
            if n==8:
                cmd(d,[sys.executable,'-IBS','-c',"import runpy,sys;sys.path.insert(0,'evidence');runpy.run_path('evidence/core.py')"],label+' core')
        elif n in (2,5):
            py('starting')
            compile('radius')
            test('0 83 300 1170 1170','WIN at d,a,gaps 1170 0 1 5')
            test('13 83 300','DONE shifts 15 cases 10 leaves 2021 nodes 356315 wins 0')
            compile('fast')
            if n==2:
                test('20 83 300','DONE shifts 34 cases 15 leaves 27271 nodes 8031301 wins 0')
                cmd(d,[sys.executable,'-IBS','-c',"import runpy,sys;sys.path.insert(0,'evidence');runpy.run_path('evidence/centers.py')"],label+' centers')
                compile('center')
                for p,count in [(47,10535568),(53,2863495)]:
                    test(f'{p} 1 2 -585 1000000 300',f'nodes {count}\nDONE')
            else:
                test('18 83 300','DONE shifts 20 cases 11 leaves 15998 nodes 2871460 wins 0')
        elif n in (3,20):
            py('check')
            compile('radius')
            check('branches 2360103' in test('13','EXCLUDED through 13'),label)
            if n==3:
                compile('packed')
                check('branches 48127676' in test('18','EXCLUDED through 18'),label)
        elif n in (9,14):
            py('audit')
            compile('search')
            for j in ('13 0','15 14'):
                test(j+' 300','total ')
            if n==14:
                test('17 16 300','total ')
                py('roots')
                compile('endpoints')
                test('22 18 300','cases 36 roots 19 calls 26771234 leaves 0')
                test('24 23 300','cases 39 roots 21 calls 41616153 leaves 0')
                compile('rough')
                test('53 1000000 300','placements 271 roots 99 calls 19705485 complete')
        elif n in (12,13):
            py('inputs')
            compile('replace')
            check('9062865' in test('16 300','COMPLETE: no survivors at budget 16'),label)
            if n==13:
                compile('fast')
                check('43819628' in test('21 300','COMPLETE no survivors for B=21'),label)
                compile('family')
                check('27514345' in test('18 300','COMPLETE no survivors for B=18'),label)
        elif n in (11,16):
            py('check')
            compile('basic')
            test('14 300','DONE 3938864')
            if n==11:
                py('roots 27 evidence/roots27.txt','tabulated calls 170268318')
                py('family')
                check(py('deviations 27 3').count('possible 0')==4,label)
                compile('accelerated')
                out=test('27 300','DONE 170268318')
                actual=[]
                for line in out.splitlines():
                    if line.startswith('root '):
                        f=line.split()
                        actual.append([int(x) for x in f[1:5]]+[343+int(f[7].split('=')[1]),int(f[6].split('=')[1]),int(f[8].split('=')[1])])
                ref=[list(map(int,line.split())) for line in (d/'evidence/roots27.txt').read_text().splitlines() if line.strip()]
                check(actual==ref,label+' root certificate')
        elif n in (18,21):
            if n==18:
                compile('basic')
                test('13 5000000','EXCLUDED 13 2076388')
            else:
                py('rows 4','ALL ROWS EXCLUDED 4 144 1396627')
                compile('pairs')
                test('19 32000000','EXCLUDED 19 25577002')
        elif n in (22,23):
            py('inputs')
            if n==23:
                compile('overlap')
                check('nodes 5482548' in test('14 79 139 300','EXCLUDED'),label)
            else:
                py('cores','uniform 133')
                py('windows')
                py('relaxation','[61, 67, 71, 83, 101, 103, 109]')
                compile('accelerated','-DTIGHTER')
                check('63253237' in test('18 79 139 300','EXCLUDED'),label)
                compile('accelerated','-DTIGHTER','-DENDS')
                test('7 47 47 300 0','POTENTIAL',wanted=1)
                check('101913119' in test('20 79 139 300 0','EXCLUDED'),label)
        else: raise ValueError(label)

from collections import Counter
from itertools import product, combinations
from math import isqrt
pvals=[n for n in range(2,344) if all(n%t for t in range(2,isqrt(n)+1))]
def nums(s):
    return tuple(map(int,s.split()))
P=nums(payload('support/engelsma.txt'))
rows=[nums(s) for s in payload('support/optimal342.txt').splitlines() if s.strip()]
points=set(P)
def blocks(A):
    return [p for p in pvals if len({x%p for x in A})==p]
def verify_sets():
    check(len(pvals)==68 and pvals[-1]==337,'prime list')
    check(len(P)==343 and P==tuple(sorted(points)) and P[0]==0 and P[-1]==2340 and not blocks(P),'record')
    check(2 in blocks(P[:-1]+(2339,)),'parity negative control')
    check(len(set(rows))==len(rows)==16,'sixteen')
    for y in rows:
        check(len(y)==342 and y==tuple(sorted(set(y))) and y[0]==0 and y[-1]==2328 and not blocks(y),'row')
        check(tuple(2328-x for x in reversed(y)) in rows,'reflection')
        for d in range(2330,2340,2):
            for end in (d,2328-d):
                bad=blocks(y+(end,))
                check(bad and (d!=2334 or 5 in bad),'extension')
    print('P + 16 rows valid. 160 impossible extensions. Parity control failed as expected.',flush=True)

def overlap():
    family=set()
    forward=[]
    for j,y in enumerate(rows,1):
        a={v+2 for v in y}
        b={2330-v for v in y}
        z=b if y[2]==8 else a
        if z==a:forward.append(j)
        check(len(z&points)==330,'row overlap')
        # Bitwise convolution by sweeping all shifts with a possible match.
        mask=sum(1<<(x+2328) for x in P)
        for sign in [1,-1]:
            row=sum(1<<(v if sign==1 else 2328-v) for v in y)
            check(max(((row<<s)&mask).bit_count() for s in range(0,4669,2))<=330,'maximum')
        family.update(z)
        check(all((1328-v//2)%q for v in z for q in pvals if 2<q<=53),'row omissions')
    check(forward==[2,3,5,7,9,11,13,15],'forward alignment index')
    check(len(family)==344 and len(family-points)==12 and min(family)==2 and max(family)==2330,'family union')
    print('Rows of overlap 330 under +2',forward,'others under reflection about 1165. Family',len(family),flush=True)
    return sorted(family)

def geometry():
    freq={p:Counter(x%p for x in P) for p in pvals}
    missing={p:(set(range(p))-set(freq[p])).pop() for p in pvals if len(freq[p])==p-1}
    check([missing[p] for p in pvals[:8]]==[1,1,1,3,5,4,4,15],'small holes')
    check([min(freq[p].values()) for p in pvals[:8]]==[343,170,85,55,30,26,19,16],'small class counts')
    good=lambda x,test: all(x%p!=missing[p] for p in test)
    for loss,extra,minima in [(13,89,29),(14,90,31),(15,93,34),(17,119,40),(18,119,41),(19,150,46),(20,154,None),(23,161,None)]:
        lo=P[-1-loss]-2338
        hi=P[loss]
        fixed=[p for p in missing if min(freq[p].values())>loss]
        U={x for x in range(lo,hi+2339,2) if good(x,fixed)}
        check(points<=U and len(U-points)==extra,('extras',loss,len(U-points)))
        if minima:check(sum(x<=hi for x in U)==minima,('minima',loss,sum(x<=hi for x in U)))
    small=[p for p in pvals if p<=53]
    add=[x for x in range(-14,2353) if x not in points and good(x,small)]
    check(add==[12,228,254,422,432,468,630,704,872,1142,1164,1310,1370,1392,1428,1680,1748,1994,2168,2324,2342],'small sieve')
    triples=set()
    for d in [2334,2336,2338]:
        for a in range(-14,15,2):
            for g,h in product(range(2,d-2328,2),repeat=2):
                forced={a,a+g,a+d-h,a+d}
                if any(not good(x,[3,5]) for x in forced):continue
                triples.add((d,a))
                changes={p for p in missing if 7<=p<=139 and any(x%p==missing[p] for x in forced)}
                check(len(changes)>=2 or changes=={59},('changes',d,a,g,h,changes))
    check(len(triples)==10,'position table')
    q=[p for p in pvals if 2<p<=43]
    holes=[(2342-missing[p])%p for p in q]
    check(holes==[1,1,1,5,11,9,9,8,5,27,19,14,30],'specified omissions')
    extras={x for x in range(8,2343,2) if good(x,q)}-points
    check(len(extras)==27,'27 spare slots')
    check(all((1328-x//2)%p for x in P for p in small[1:]),'dyadic control')
    Z={x for x in P if x>=44}|{2378,2382,254,432,468,630,704}
    check(len(Z)==343 and max(Z)-min(Z)==2338 and len(Z-points)==7 and blocks(Z)==[61,67,71,83,101,103,109],'weak sieve control')
    print('Checked forced classes, placement counts, individual sieve consequences and weak control.',flush=True)

def interim():
    marks=(-2,0,2328,2332)
    simple=[]
    for y in rows:
        a=sum(x%3==2 for x in y)
        simple.append(a or min(sum(x%7==r for x in y) for r in (2,3,6)))
    check(min(simple)>=50,'two prime core obstruction')
    for primes in [(3,7),(3,7,23)]:
        minima=[]
        for row in rows:
            choices=[[sum(1<<j for j,x in enumerate(row) if x%p==r) for r in range(p) if all(z%p!=r for z in marks)] for p in primes]
            def weight(family):
                union=0
                for option in family:union|=option
                return union.bit_count()
            minima.append(min(weight(f) for f in product(*choices)))
        print('Supplied core prime selection',primes,min(minima),flush=True)
    print('One-prime losses by row',simple,flush=True)
    # Take a union only over allowed classes at primes where every allowed
    # omission costs something. Ignore additional primes past the stated
    # Cartesian product bound for the survey over translated optima.
    results={}
    for y in rows:
        residues={}
        for p in pvals:
            masks=[0]*p
            for j,x in enumerate(y): masks[x%p]|=1<<j
            if masks.count(0)<=4: residues[p]=masks
        for d in range(2334,2340,2):
            for g,h in product(range(2,d-2328,2),repeat=2):
                if h<g or (d==2334 and (g,h)!=(2,4)):continue
                for a in range(0,d-2327,2):
                    req=(-a,g-a,d-h-a,d-a)
                    for m in ((1,3) if d==2334 else (None,)):
                        forced=0
                        groups=[]
                        ways=1
                        for p,mask in residues.items():
                            candidates=set(range(p))-{x%p for x in req}
                            if p==5 and m is not None:
                                candidates &= {(m-a)%p}
                            if not candidates: break
                            choices=[mask[r] for r in candidates]
                            if 0 in choices or ways*len(choices)>10000: continue
                            ways*=len(choices)
                            if len(choices)==1: forced|=choices[0]
                            else: groups.append(choices)
                        else:
                            best=343
                            for selection in product(*groups):
                                lost=forced
                                for mask in selection: lost|=mask
                                best=min(best,lost.bit_count())
                            results.setdefault((d,m),[]).append(best)
    table={k:(len(v),min(v)) for k,v in results.items()}
    check(table=={(2334,1):(64,67),(2334,3):(64,133),(2336,None):(240,34),(2338,None):(288,68)},table)
    print('Contained rows, cases and minima',table,flush=True)
    return table

def core_minima():
    expected=[
        [171,67,67,170,67,172,67,171,67,172,67,172,67,172,67,172],
        [213,133,134,212,133,214,134,213,133,214,133,214,134,214,134,214]
    ]
    for miss,vector in zip((1,3),expected):
        actual=[]
        for row in rows:
            locked=(-2,0,2328,2332)
            groups=[]
            for p in pvals:
                eligible=set(range(p))-{x%p for x in locked}
                if p==5:eligible &={(miss-2)%5}
                check(eligible,'forced prime')
                occupied={x%p for x in row}
                if eligible-occupied:continue
                groups.append([sum(1<<j for j,x in enumerate(row) if x%p==r) for r in eligible])
            groups.sort(key=len)
            def cost(i,used,cap):
                current=used.bit_count()
                if current>=cap:return cap
                if i==len(groups):return current
                for candidate in groups[i]:
                    cap=min(cap,cost(i+1,used|candidate,cap))
                return cap
            actual.append(cost(0,0,343))
        check(actual==vector,('core',miss,actual))
        print('Core losses under missing',miss,actual,flush=True)

def deviations():
    # A site requires all its original forbidden classes to be changed.
    # Partition the sites by exactly that subset and skip groups of >3.
    # Branch on the smallest changed prime first.
    odd=[p for p in pvals if 2<p<=113]
    rec={x//2 for x in P}
    forbidden={}
    for p in odd:
        h=set(range(p))-{x%p for x in rec}
        check(len(h)==1,'unique hole')
        forbidden[p]=h.pop()
    groups={}
    for x in range(1172):
        key=tuple(p for p in odd if x%p==forbidden[p])
        groups[key]=groups.get(key,0)|(1<<x)
    ref=sum(1<<x for x in rec)
    delete={p:[sum(1<<x for x in range(r,1172,p)) for r in range(p) if r!=forbidden[p]] for p in odd}
    def possible(sites,changed):
        if (sites&~ref).bit_count()<28 or sites.bit_count()<343:return False
        if not changed:return True
        return any(possible(sites & ~bad,changed[1:]) for bad in delete[changed[0]])
    count=[]
    for size in range(4):
        n=0
        for changed in combinations(odd,size):
            n+=1
            candidates=sum(groups.get(key,0) for j in range(size+1) for key in combinations(changed,j))
            check(not possible(candidates,changed),('deviation alternative',changed))
        count.append(n)
    check(count==[1,29,406,3654],count)
    print('Changes through 113, rejected subsets',count,flush=True)

def audited_sources():
    for name in pins:
        payload(name)
    check(len(pins)==125,'pin count')
    for n in range(1,25):
        tag='paper-%02d'%n
        check(payload(tag+'/paper.txt').decode().strip()==tag,tag)
        check((base/tag/'report.md').exists()==(n!=15),tag+' report presence')
    print('Checked 125 files and 24 paper labels.',flush=True)


def build_cases(family):
    cases=[('P',P,0,3,337,1),('relax',P,7,2,47,1),
           ('free',P,19,0,139,0),('fixed',P,21,1,337,0),
           ('family',family,19,1,337,0),('gap',P,29,2,337,0)]
    cases.extend(('row'+str(j),row,4,0,337,0) for j,row in enumerate(rows,1))
    data=''.join(' '.join(map(str,(name,len(ref),loss,mode,p,expected,*ref)))+'\n'
                 for name,ref,loss,mode,p,expected in cases)
    return cases,data

def check_trace(cases,result):
    results=[s.split() for s in result.splitlines() if ' roots ' in s]
    check(len(results)==len(cases),'incomplete independent replay')
    observed={s[0]:(int(s[2]),int(s[4])) for s in results}
    for key,pair in {'P':(1,1),'relax':(1,1),'free':(37,65869691),'fixed':(41,98552958),'family':(38,65412098)}.items():
        check(observed.get(key)==pair,('trace',key,observed.get(key)))
    for fields,(name,ref,loss,mode,p,expected) in zip(results,cases):
        check(fields[0]==name and int(fields[2])>=0 and int(fields[4])>=0
              and fields[5]=='found' and int(fields[6])==expected,fields)

def independent(family):
    cases,data=build_cases(family)
    with tempfile.TemporaryDirectory(dir=Path.cwd(),ignore_cleanup_errors=True) as td:
        d=Path(td).resolve()
        source=Path(__file__).resolve().with_name('independent.cpp')
        (d/'independent.cpp').write_bytes(source.read_bytes())
        cmd(d,['c++','-O3','-std=c++17','independent.cpp','-o','examine'],'compile independent')
        result=cmd(d,['./examine'],'independent replay','row16 roots',stdin=data)
        print(result,flush=True)
        check_trace(cases,result)

def additional(n):
    # Two independently reviewed supplemental claims. One isolated
    # executable in each temporary directory.
    tag='paper-%02d'%n
    name='center' if n==2 else 'rough'
    with tempfile.TemporaryDirectory(dir=Path.cwd(),ignore_cleanup_errors=True) as td:
        d=Path(td).resolve()
        (d/'side.cpp').write_bytes(payload(tag+'/evidence/'+name+'.cpp'))
        cmd(d,['c++','-O3','-std=c++17','side.cpp','-o','side'],tag+' compile '+name)
        if n==2:
            cmd(d,['./side','47','1','2','-585','1000000','300'],tag+' shared omissions','nodes 10535568\nDONE')
        else:
            cmd(d,['./side','53','1000000','300'],tag+' dyadic omissions','placements 271 roots 99 calls 19705485 complete')

if __name__=='__main__':
    started=time.monotonic()
    own=time.process_time()
    audited_sources()
    verify_sets()
    family=overlap()
    geometry()
    interim()
    core_minima()
    deviations()
    print('Data checks cpu %.3f elapsed %.3f'%(time.process_time()-own,time.monotonic()-started),flush=True)
    if len(sys.argv)==2:
        independent(family)
        additional(2)
        additional(14)
    elif sys.argv[2:]==['--data']:
        pass
    elif sys.argv[2]=='--paper' and len(sys.argv)==4:
        n=int(sys.argv[3])
        check(1<=n<=24,'paper integer 1 through 24')
        replay(n)
    else:
        raise SystemExit('usage: python3 -IBS verify.py PACKET_DIR [--data | --paper N]')
    r=resource.getrusage(resource.RUSAGE_CHILDREN)
    print('Checks complete. CPU %.3f elapsed %.3f'%(time.process_time()-own+r.ru_utime+r.ru_stime,time.monotonic()-started))
