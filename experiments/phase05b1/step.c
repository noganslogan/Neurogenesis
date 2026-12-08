/* Code generation inserts the exact reference expressions and source. */
#include <math.h>
#define N 19
static void rhs(const double *y,const double *p,double drive,double u,int target,double *d) {
    const double source=target ? fmax(0.,SOURCE_EXPR) : u;
    RHS_BODY
}
int segment(double *y,const double *p,double duration,double drive,int n,double requested_dt,
            double u,int target,double *info) {
    const double nominal=duration/n, da=y[4]+y[5]+y[6], l=y[3], v=y[5], b=y[0]+y[1];
    double k1[N],k2[N],k3[N],k4[N],tmp[N];
    info[0]=y[6]; info[1]=y[0]; info[2]=0.;
    for(double t=0.; t<duration;) {
        /* Resolve the narrow autoreceptor response during initial E rise. */
        double h=fmin(duration-t, drive>1. && y[6]<.04 ? nominal/64. : nominal);
        t += h;
        rhs(y,p,drive,u,target,k1);
        for(int j=0;j<N;j++) tmp[j]=y[j]+h*k1[j]/2;
        rhs(tmp,p,drive,u,target,k2);
        for(int j=0;j<N;j++) tmp[j]=y[j]+h*k2[j]/2;
        rhs(tmp,p,drive,u,target,k3);
        for(int j=0;j<N;j++) tmp[j]=y[j]+h*k3[j];
        rhs(tmp,p,drive,u,target,k4);
        for(int j=0;j<N;j++) y[j]+=h*(k1[j]+2*k2[j]+2*k3[j]+k4[j])/6.;
        for(int j=0;j<9;j++) {
            if(!isfinite(y[j]) || y[j]<0.) return 1;
            info[1]=fmin(info[1],y[j]);
        }
        info[0]=fmax(info[0],y[6]);
        double r=fabs(y[4]+y[5]+y[6]-da-y[11]+y[15]+y[16]+y[17]);
        r=fmax(r,fabs(y[3]-l-y[10]-y[18]+y[11]));
        r=fmax(r,fabs(y[5]-v-y[13]+y[14]+y[9]));
        info[2]=fmax(info[2],fmax(r,fabs(y[0]+y[1]-b)));
    }
    return 0;
}
