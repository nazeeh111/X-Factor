// Supporting-plane certificate for n=208. See report.md for derivation.
I constPow(I x,int n){
    I y(F);
    for(;n;n>>=1){
        if(n&1)y=y*x;
        if(n>1)x=x*x;
    }
    return y;
}
struct Tangent {
    I c,i,j,w;
    Tangent(R z){
        // Choose exact dyadic tangency points. Any positive pair is valid.
        R t=z-10*F-F/5; I x(F*99226/100000-6*t/10000+dn(t,t)/2500),y(F*99894/100000+13*t/100000);
        I b=inv(constPow(y,207));
        c=constPow(x,207)*b;
        i=c*small_div(I(F)+(I(F)-x)*I(207*F),208);
        j=small_div(I(F)+(I(F)-y)*I(207*F)-b,208);
        w=small_div(b,208);
    }
};
struct Plane{
    static constexpr R r0=F*311/1000;
    I P,D,G,H;
    R lowerT,bfac1,bfac3;
    R r0min,r1max,s0min,s1min,y0max,y1min,kmin,kmax,zmin,zmax;
    Plane(const Data&q,R z){
        const Tangent t(z);
        static const I logx=-logr(r0);
        A r{I(r0)},c=q.L*A(t.c),T=q.L*A(t.i)+A(t.j);
        A term=expA(q.k*A(logx))/q.Z;
        A g=q.Y0-q.Y1*r+term,der=-q.Y1-q.k*term/r;
        // Terms without the warm corrections E.
        A center=T*g-c*(q.A0-q.a*r)-(q.d*r-q.D0);
        A slope=T*der+c*q.a-q.d;
        P=center.range();D=slope.range();G=g.range();H=der.range();
        lowerT=T.range().l;bfac1=up(q.L.range().h,t.w.h);bfac3=ud(bfac1,q.M.range().l);
        r0min=q.R0.range().l;r1max=q.R1.range().h;
        s0min=q.S0.range().l;s1min=max(R(0),q.S1.range().l);
        y0max=q.Y0.range().h;y1min=max(R(0),q.Y1.range().l);
        kmin=max(F,q.k.range().l);kmax=q.k.range().h;
        zmin=q.Z.range().l;zmax=q.Z.range().h;
    }
    R E(R r) const{
        R Rlo=max(R(0),r0min-up(r1max,r)),Slo=max(R(0),s0min+dn(s1min,r));
        R Gmax=y0max-dn(y1min,r)+ud(expo(up(kmax,-logr(r).l)).h,zmin);
        check(Gmax>0);
        return up(bfac1,p208(F-ld(Rlo,Gmax)))+up(bfac3,p208(F-ld(Slo,Gmax)));
    }
    bool time(R lo,R hi,int dep) const{
        calls++;
        R e;
        // Each individual negative power term is maximal at some endpoint.
        // Use a common global bound for term 3 by evaluating it at lo.
        R Slo=max(R(0),s0min+dn(s1min,lo));
        R Gmax=y0max-dn(y1min,lo)+ud(expo(up(kmax,-logr(lo).l)).h,zmin);
        R h3=up(bfac3,p208(F-ld(Slo,Gmax)));
        e=max(E(lo),E(hi))+h3;
        if(e>=lowerT)return false;
        R base=P.l-up(e,G.h);
        I der=D-I(e)*H;
        I del(lo-r0,hi-r0);
        R simple=base+(der*del).l;
        if(simple>0)return true;
        // Curvature over the full hull of r0 and the slice.
        R right=max(r0,hi);
        R curv=dn(dn(lowerT-e,kmin),kmin+F);
        curv=dn(curv,ld(expo(dn(kmin,-logr(right).h)).l,zmax));
        curv=ld(curv,up(right,right));
        R slope=der.maxabs();
        R corr=ud(up(slope,slope),2*curv);
        R minimum=base-corr;
        if(hi<r0)minimum=max(minimum,simple+dn(curv/2,dn(r0-hi,r0-hi)));
        if(lo>r0)minimum=max(minimum,simple+dn(curv/2,dn(lo-r0,lo-r0)));
        if(minimum>0)return true;
        if(dep==0)return false;
        R mid=(lo+hi)/2;
        return time(lo,mid,dep-1)&&time(mid,hi,dep-1);
    }
};
