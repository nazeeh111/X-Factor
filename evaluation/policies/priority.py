"""Exact sequential design under observation loss. No submitted program is executed."""
import ast
from functools import cache
from itertools import combinations
import operator

COLUMNS = ("k","n","d","w","q","u","b","p","s","r")
OPS = {ast.Add:operator.add, ast.Sub:operator.sub, ast.Mult:operator.mul,
       ast.FloorDiv:operator.floordiv, ast.Mod:operator.mod}
CMP = {ast.Lt:operator.lt, ast.LtE:operator.le, ast.Eq:operator.eq, ast.NotEq:operator.ne,
       ast.Gt:operator.gt, ast.GtE:operator.ge}


def expression(source):
    """Validate all branches up front. Interpret the expression over bounded integers."""
    if type(source)!=str or not source.isascii() or not 0<len(source)<=512 or any(c in source for c in "#\r\n"):
        raise ValueError("Use one short ASCII expression")
    tree=ast.parse(source.strip(),mode="eval")
    if sum(1 for _ in ast.walk(tree))>128:
        raise ValueError("Too many nodes")

    def plan(node):
        if isinstance(node,ast.Constant) and type(node.value)==int and 0<=node.value<=1000000:
            return lambda r:node.value
        if isinstance(node,ast.Name) and node.id in COLUMNS:
            return lambda r:r[node.id]
        if isinstance(node,ast.UnaryOp) and isinstance(node.op,ast.USub):
            fn=plan(node.operand)
            return lambda r:-fn(r)
        if isinstance(node,ast.BinOp) and type(node.op) in OPS:
            left,right,fn=plan(node.left),plan(node.right),OPS[type(node.op)]
            return lambda r:fn(left(r),right(r))
        if isinstance(node,ast.IfExp) and isinstance(node.test,ast.Compare):
            cond=node.test
            if len(cond.ops)==1 and type(cond.ops[0]) in CMP:
                a,b,op=plan(cond.left),plan(cond.comparators[0]),CMP[type(cond.ops[0])]
                yes,no=plan(node.body),plan(node.orelse)
                return lambda r:yes(r) if op(a(r),b(r)) else no(r)
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and not node.keywords:
            if node.func.id in ("min","max") and 2<=len(node.args)<=4:
                args=list(map(plan,node.args))
                fn=min if node.func.id=="min" else max
                return lambda r:fn(arg(r) for arg in args)
            if node.func.id=="abs" and len(node.args)==1:
                arg=plan(node.args[0])
                return lambda r:abs(arg(r))
        raise ValueError("Outside the registered arithmetic language")
    return plan(tree.body)


def volume(rows):
    if not rows:
        return 1
    def dot(a,b):
        return sum(i*j for i,j in zip(a,b))
    if len(rows)==1:
        return dot(rows[0],rows[0])
    if len(rows)==2:
        v,w=rows
        return dot(v,v)*dot(w,w)-dot(v,w)**2
    x,y,z=zip(*rows)
    a,b,c,d,e,f=dot(x,x),dot(x,y),dot(x,z),dot(y,y),dot(y,z),dot(z,z)
    return a*d*f+2*b*c*e-a*e*e-d*c*c-f*b*b


class Panel:
    def __init__(self, points, lost):
        self.points=tuple(tuple(p) for p in points)
        self.lost=lost
        self.n=5+lost
        if (lost not in (1,2) or len(self.points)!=13 or len(set(self.points))!=13
                or not all(len(p)==3 and all(type(v)==int and abs(v)<=24 for v in p) for p in self.points)):
            raise ValueError("Bad panel")
        self.ids=tuple(range(len(points)))
        self.det=cache(lambda indices:volume([self.points[i] for i in indices]))
        self.robust=cache(self._robust)
        self.options=cache(self._options)

    def _robust(self,indices):
        keep=max(0,len(indices)-self.lost)
        values=[self.det(combo) for combo in combinations(indices,keep)]
        return min(values),sum(v*v for v in values),max(values)

    def optimum(self):
        return max((self.robust(ids)[0],ids) for ids in combinations(self.ids,self.n))

    def _options(self,prefix):
        # Tie breaking uses input order. Only prospective one-step features are supplied.
        result={}
        for i in self.ids:
            if i in prefix:
                continue
            current=tuple(sorted((*prefix,i)))
            k=len(current)
            w,q,u=self.robust(current)
            after=[tuple(sorted((*current,j))) for j in self.ids if j not in current] if k<self.n else []
            values=[self.robust(x)[0] for x in after]
            result[i]=dict(k=k,n=self.n,d=self.det(current),w=w,q=q,u=u,r=self.det((i,)),
                           b=max(values,default=0),s=sum(values),p=max(map(self.det,after),default=0))
        return result

    def construct(self,score):
        path=[]
        for _ in range(self.n):
            options=self.options(tuple(sorted(path)))
            path.append(max(options,key=lambda i:score(options[i])))
        return path,self.robust(tuple(sorted(path)))[0]


def assess(panels,source):
    fn=expression(source)
    choices=[]
    for panel,best in panels:
        path,value=panel.construct(fn)
        if not 0<=value<=best or best<=0:
            raise ValueError("Control bound failed")
        choices.append(dict(sequence=path,minimum=value,maximum=best,ppm=1000000*value//best))
    return sum(row["ppm"] for row in choices)//len(choices),choices
