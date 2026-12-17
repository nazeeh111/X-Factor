"""Rational support for the short uniform comparison."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'support'/'frontiers'/'physics'/'review'))
from rounding_proof import F,low,high,require,proof
proof()
for a,b,c in [('2.5','9.5','.76'),('1.015','9.5','.89'),('10.5','9.5','.33')]:
    require(low(-F(a)/F(b))>F(c),'conductance')
for a,b,c in [('-9.5','10.5','.5'),('-1.005','10.5','.91'),('.15','9.5','1.02'),('1.015','9.5','1.12')]:
    require(high(F(a)/F(b))<F(c),'upper bound')
require(2*F('1.98')>3*(F('.91')*F('2.12')-F('.66')),'rates')
require(F('1.434')**2<8*F('.266'),'slope gap')
require(3*(F(1,3)-F(13,113))*F('1.642')/F('1.7')/4 < F('.16'),'top spread')
require(F(9,29)*(1-F('.16')/(1+F(39,113))) > F(366,1366),'cubic')
print('All short-proof bounds checked.')
