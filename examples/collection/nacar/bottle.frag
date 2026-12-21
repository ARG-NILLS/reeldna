#version 330
// Orthographic tabletop camera, revolved glass, translated pipette and studio stripboxes.
uniform float t;
uniform vec2 size;
uniform sampler2D label;
out vec4 film;
const vec3 sun = vec3(1.,.84,.62);
int shot;
float time, yaw, rot, pitch;
mat2 rotate(float a) {return mat2(cos(a),sin(a),-sin(a),cos(a));}
float sq(float a) {return a*a;}
float band(float a,float w){return exp(-sq(a/w));}
float rnd(vec2 p){
    vec3 p3=fract(vec3(p.xyx)*.1031);
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
float satin(vec3 p){
    return .5*sin(67.*p.x+4.*p.z)*sin(26.*p.y-3.*p.z)+.2*sin(110.*p.x+80.*p.y);
}
vec3 studio(vec3 d){
    float az=atan(d.x,d.z)+.25*sin(1.7*t);
    float s=.65+.3*d.y;
    vec3 c=mix(vec3(.85,.47,.3),vec3(.25,.11,.07),s);
    c=mix(c,vec3(.035,.01,.005),band(az-.35,.53));
    c+=vec3(1.,.89,.8)*(.95*band(az+.65,.16)+.88*band(az-1.24,.38)+2.*band(az+2.25,.4));
    c+=vec3(1.,.99,.92)*(2.*band(az+1.04,.028)+1.7*band(az-1.88,.046)+.7*band(az-1.56,.057));
    c=mix(c,vec3(.07,.04,.02),smoothstep(.6,.85,abs(d.y)));
    return c+1.25*band(d.y-.75,.07)+.7*band(d.y+.77,.13);
}
vec3 backdrop(vec2 p){
    float sunline=p.y-.83*p.x+.13*sin(1.6*t);
    vec3 c=mix(vec3(.61,.28,.14), vec3(1.,.885,.71),smoothstep(-1.4,.45,p.x+.4*p.y));
    c+=.13*sun*band(sunline-.1,.48);
    c-=.22*sun*band(sunline-1.57,.38);
    c-=.27*sun*band(sunline+1.48,.36);
    c+=.19*sun*band(sunline+1.22,.085);
    c+=.09*sun*band(sunline+1.12,.037);
    float w=sin(p.y*2.+sin(2.*p.x+t))+.24*sin(5.*p.x-1.3*t)+.09*cos(7.*p.y+t);
    c+=.16*sun*band(w+.27,.15)*smoothstep(.58,1.6,length(p));
    return c;
}
float lathe(float x,float y,float r,float h,float k){
    vec2 q=abs(vec2(x,y))-vec2(r,h)+k;
    return length(max(q,0.))+min(max(q.x,q.y),0.)-k;
}
vec2 nearer(vec2 a,vec2 b){return a.x<b.x?a:b;}
vec2 model(vec3 p){
    float r=length(p.xz);
    float y=p.y;
    if(shot==1){
        float fall=pow(max(0.,time-.61),2.)*10.;
        float drop=.135+.15*min(.73,time);
        float stem=lathe(r,y-1.42,.128,1.24,.077);
        vec2 glass=vec2(stem,6.);
        vec2 fluid=vec2(length(vec2(r,(y-.16+drop+fall)*.81))-drop*.84,7.);
        float h=clamp(.5+.5*(fluid.x-glass.x)/.09,0.,1.);
        return vec2(mix(fluid.x,glass.x,h)-.09*h*(1.-h),mix(7.,6.,step(.72,h)));
    }
    vec2 body=vec2(lathe(r,y+.70,.72,1.055,.165),1.);
    vec2 base=vec2(lathe(r,y+1.677,.677,.078,.074),2.);
    vec2 neck=vec2(lathe(r,y-.37,.357,.116,.062),2.);
    vec2 collar=vec2(lathe(r,y-.688,.432,.268,.025),3.);
    vec2 ring=vec2(lathe(r,y-.437,.437,.024,.012),3.);
    vec2 rubber=vec2(lathe(r,y-1.30,.253,.454,.244),4.);
    vec2 port=vec2(lathe(r,y-1.005,.274,.094,.067),4.);
    return nearer(nearer(nearer(body,base),nearer(neck,collar)),nearer(ring,nearer(rubber,port)));
}
vec3 normal(vec3 p){
    const vec2 k=vec2(.00026,-.00026);
    return normalize(k.xyy*model(p+k.xyy).x+k.yyx*model(p+k.yyx).x+
                     k.yxy*model(p+k.yxy).x+k.xxx*model(p+k.xxx).x);
}
vec3 mist(vec3 p,vec3 n,vec3 v,float id){
    float f=pow(clamp(1.+dot(n,v),0.,1.),2.2);
    vec3 r=reflect(v,n);
    vec3 reflection=studio(r);
    float y=p.y;
    float x=p.x;
    float h=dot(n,normalize(vec3(-.7,.65,.64)));
    float a=atan(p.x,p.z)+yaw;
    if (id>5.) {
        vec3 rd=refract(v,n,.68);
        vec3 w=studio(-rd*vec3(2.4,1.,1.));
        vec3 c=backdrop(vec2(-n.x*2.+.25,rd.y-2.*n.y));
        c*=vec3(1.,.82,.56)*(.94-.45*f);
        c+=w*sun*.27;
        c-=vec3(.34,.26,.14)*band(length(n.xy)-.85,.083);
        c+=vec3(.5,.43,.32)*band(length(n.xy)-.72,.059);
        c+=sun*.33*band(n.y+.66,.21)*band(n.x-.24,.46);
        if(id<6.5){
            c*=.73+.22*band(x,.072);
            c+=vec3(.32,.25,.12)*band(abs(x)-.086,.009);
            c-=vec3(.19,.14,.11)*band(abs(x)-.066,.012);
        }
        return mix(c,reflection,.16+.67*f)+.16*reflection;
    }
    if(id>3.5){
        vec3 c=vec3(1.,.935,.83)*(.71+.23*h);
        c*=.66+.34*smoothstep(.95,1.07,y);
        return c+.095*f*sun+.034*reflection+vec3(.014*satin(p));
    }
    if(id>2.5){
        float line=(rnd(vec2(floor(y*1140.),0.))-.5)*.038;
        return (.23*sun+reflection*.70)*vec3(1.,.79,.59)+line-.21*band(y-.455,.006);
    }
    float bottom=smoothstep(1.46,1.59,-y);
    vec3 c=mix(vec3(.64,.255,.105),vec3(.98,.64,.32),.48+.43*sin(3.6*x+.45*sin(t)+.55));
    c+=vec3(.095,.13,.105)*band(y+.81,.82);
    c=mix(c,vec3(.38,.103,.03),.6*band(y-.235,.18)+.78*band(y+1.495,.10));
    c+=sun*.19*band(y-.16,.018);
    c-=sun*.08*band(y-.10,.025);
    c*=1.-.65*f;
    c=mix(c,reflection*sun*.42+.32*sun,bottom);
    if(id<1.5){
        vec2 uv=vec2(.5+a/2.5,(.144-y)/1.595);
        if (min(uv.x,uv.y)>0. && max(uv.x,uv.y)<1.){
            vec3 ink=texture(label,uv).rgb;
            vec3 paper=(.825+.121*h+.075*f)*vec3(1.,.969,.90);
            c=mix(vec3(.255,.109,.044),paper,ink.r)+.09*reflection;
            if(ink.g<ink.r-.14)c=(.18+reflection*.78)*sun;
            return c;
        }
    }
    if (n.y<-.97) c=vec3(.48,.24,.1)+sun*.37*band(r.z,.55)+sun*.20*band(length(p.xz)-.52,.036);
    return c+reflection*(.18+.37*f+.1*bottom)+.22*sun*band(y+1.553,.021);
}
vec3 grade(vec3 p){
    return clamp(p,0.,1.)+.095*max(p-1.,0.);
}
void main(){
    shot=int(t/3.);
    time=fract(t/3.);
    vec2 uv=(2.*gl_FragCoord.xy-size)/size.x;
    uv.y=-uv.y;
    float span=1.55;
    vec2 target=vec2(0.);
    pitch=.065;
    rot=0.;
    yaw=.0;
    if (shot==0){
        span=.92+.17*time;
        target.y=-.50-.17*time;
        rot=.26-.14*time;
        yaw=-.425+.56*(1.-pow(1.-time,2.));
        pitch=.07-.16*time;
    } else if(shot==1) {
        span=.71-.09*time;
        target=vec2(.045,.035-.23*time);
        yaw=0.;
        rot=-.057;
        pitch=.035;
    } else if(shot==2){
        span=1.34+.15*time;
        rot=-.39+.22*time;
        yaw=.53-.72*(1.-pow(1.-time,2.));
        pitch=-.12+.22*time;
        target.y=.24-.16*time;
    } else {
        span=1.575+.10*time;
        pitch=.047;
        yaw=-.14*pow(1.-time,2.);
        target=vec2(0.,.17);
    }
    vec2 center=uv*span;
    vec3 origin=vec3(rotate(rot)*center+target,4.);
    vec3 dir=vec3(0.,0.,-1.);
    origin.yz=rotate(-pitch)*origin.yz;
    dir.yz=rotate(-pitch)*dir.yz;
    vec3 col=backdrop(uv);
    if(shot==3){
        float plane=uv.y+1.15;
        col=mix(col,col*1.02-.045*sun,(1.-smoothstep(-.17,.09,plane)));
        float height=uv.y+(1.755+.17)/span;
        col-=sun*.28*band(height-.095*uv.x,.06)*band(uv.x-.24,.49);
        col-=sun*.49*band(height,.049)*band(uv.x,.29);
        col+=sun*.22*band(height-.11*uv.x,.013)*band(uv.x-.60,.32);
    }
    float depth=0.;
    for(int i=0;i<85;i++){
        vec3 p=origin+dir*depth;
        vec2 d=model(p);
        if(d.x<.00018) {
            vec3 n=normal(p);
            col=mist(p,n,dir,d.y);
            break;
        }
        depth+=d.x;
        if(depth>6.) break;
    }
    if(shot==1 || shot==2){
        for(int j=0;j<7;j++){
            float k=float(j);
            vec2 o=vec2((mod(k,2.)-.5)*(1.25+.72*rnd(vec2(k,.12)))+.079*sin(t+k), -1.65+k*.56+.28*sin(k*4.)+.59*time);
            float rad=.035+.21*pow(rnd(vec2(k+1.,.74)),2.);
            vec2 s=(uv-o)/rad;
            if(dot(s,s)<1. && depth>6.) {
                vec3 n=vec3(s,sqrt(1.-dot(s,s)));
                col=mist(n,n,vec3(0.,0.,-1.),7.);
            }
        }
    }
    col-=.034*sun*dot(uv,uv);
    film=vec4(grade(col)+.024*(rnd(gl_FragCoord.xy+fract(t)*294.)-.5),1.);
}
