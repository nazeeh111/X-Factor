"""Compile the fixed solver with a checkpoint at a selected recursion depth."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import read,edit
from run import call


def assemble():
    text=read("gen0.cpp","d176449abef2e3330a1fe4f1f52e80327a26a97c086cf891d21c3c50b18fba20")
    text=edit(text, "    string trace;", """    string trace;
    int frontier=-1;
    struct Pending {Box box; int timed;};
    vector<Pending> tasks;""")
    text=edit(text,"        ++nodes;","""        ++nodes;
        if (depth==frontier) {
            tasks.push_back({b,timed});
            trace+='?';
            return;
        }""")
    return "#define PROOF_LIBRARY\n"+text


if __name__=="__main__":
    Path("cut.cpp").write_text(assemble())
    call("build-parts",["c++","-std=c++17","-O3","-pthread","chunks.cpp","-o","pieces"])
