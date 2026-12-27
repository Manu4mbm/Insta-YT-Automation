// for every cell: the lowest sea level at which the sea reaches it (priority flood). g++ -O3 -march=native
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <queue>
#include <cstdint>
#include <algorithm>
using namespace std;
int main(int c,char**v){int W=atoi(v[4]),H=atoi(v[5]);size_t n=(size_t)W*H;vector<float> h(n),E(n,1e9f);vector<uint8_t> s(n);FILE*f=fopen(v[1],"rb");if(fread(h.data(),4,n,f)!=n)return 1;fclose(f);f=fopen(v[2],"rb");if(fread(s.data(),1,n,f)!=n)return 1;fclose(f);
 const int Q=4000;vector<vector<uint32_t>> b(Q*10+2);auto q=[&](float e){int k=(int)(e*10)+0;return min(max(k,0),Q*10+1);}; // 0.1 m buckets
 for(size_t i=0;i<n;i++)if(s[i]){E[i]=0;b[0].push_back(i);}
 for(size_t k=0;k<b.size();k++){for(size_t j=0;j<b[k].size();j++){uint32_t i=b[k][j];if(q(E[i])!=(int)k)continue;int x=i%W,y=i/W;for(int d=0;d<8;d++){static const int dx[]={1,-1,0,0,1,1,-1,-1},dy[]={0,0,1,-1,1,-1,1,-1};int X=x+dx[d],Y=y+dy[d];if(X<0||Y<0||X>=W||Y>=H)continue;size_t m=(size_t)Y*W+X;float e=max(E[i],max(h[m],0.f));if(e<E[m]){E[m]=e;b[q(e)].push_back(m);}}}vector<uint32_t>().swap(b[k]);if(k>4000)break;}
 f=fopen(v[3],"wb");fwrite(E.data(),4,n,f);fclose(f);}
