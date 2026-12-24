// テクスチャ座標と深度を三角形ごとに描画。正射影、頂点は u,v,x,y,z。
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
extern "C" void project(int w,int h,int nx,int ny,const float* v,float* out){
    vector<float> z(w*h,-10000.f);
    auto tri=[&](const float *a,const float *b,const float *c){
        float x=a[2],y=a[3],bx=b[2]-x,by=b[3]-y,cx=c[2]-x,cy=c[3]-y,d=bx*cy-cx*by;
        if(fabs(d)<0.0001f) return;
        int l=max(0,(int)ceil(min({x,b[2],c[2]}))),r=min(w-1,(int)floor(max({x,b[2],c[2]})));
        int t=max(0,(int)ceil(min({y,b[3],c[3]}))),e=min(h-1,(int)floor(max({y,b[3],c[3]})));
        for(int j=t;j<=e;++j)for(int i=l;i<=r;++i){
            float u=((i-x)*cy-(j-y)*cx)/d,p=((j-y)*bx-(i-x)*by)/d,q=1.f-u-p;
            if(min({u,p,q})<-.0001f) continue;
            int n=j*w+i;
            float dep=q*a[4]+u*b[4]+p*c[4];
            if(dep<z[n])continue;
            z[n]=dep;
            out[2*n]=q*a[0]+u*b[0]+p*c[0];
            out[2*n+1]=q*a[1]+u*b[1]+p*c[1];
        }
    };
    for(int j=0;j<ny-1;j++)for(int i=0;i<nx-1;i++){
        const float *a=v+5*(i+nx*j),*b=a+nx*5;
        tri(a,a+5,b);tri(a+5,b+5,b);
    }
}
