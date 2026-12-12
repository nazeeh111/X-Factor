# Exact-size constraints for the 114-vertex obstruction

Fix a least direction of multiplicity t and let A be the larger layer with 64-d vertices. The other layer B has exactly b=50+d vertices. Its edge cap is min(b-1,b-ceil(t/2)), additionally at most 48 for b=57 by the supplied dense Q7 lemma. The first two bounds follow from acyclicity and the degree sum with t crossing edges. Thus the 56-vertex relaxation in the supplied checker can be lowered for d<6.

For fixed full crossing set J and outside neighborhood N, bound the free part U=complement(A union N) by c(U)=floor(sum over vertices of min(2,degree_U)/2). For each vertex y in N having k>=1 neighbors in J, k>2 forbids occupation. Each retained y spends k units of the t available J incidences and contributes at most two edges outside the free part. If q vertices of N have k=1, the contact count is at most min(t,floor((t+q)/2)), and hence B has at most c(U)+min(2t,t+q) edges. Further, q may be replaced by the number of vertices in J that have any private neighbor because each J vertex can accept at most one. This strengthens the supplied residual bound without assuming all vertices in U survive.

The supplied 115-vertex exclusion and fixed 57-vertex test do not settle this case. No global bound follows until all required cuts are covered.
