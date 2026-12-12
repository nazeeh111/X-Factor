from pathlib import Path
s=Path('support/frontiers/scheduling/search.cpp').read_text()
s=s.replace('int main() {','int limit;\nint main(int argc,char** argv) {\n    limit=atoi(argv[1]);').replace('calls>1000000','calls>limit').replace('int search(State& s','extern int limit;\nint search(State& s').replace('else if (search(s)!=-1) return 1;', '''else if (search(s)!=-1) {fprintf(stderr,"miss %d %d\\n",restricted,calls);continue;}
        fprintf(stderr,"pass %d %d\\n",restricted,calls);''').replace('printf("\\n");','printf("\\n"); fflush(stdout);')
Path('build/finder.cpp').write_text(s)
