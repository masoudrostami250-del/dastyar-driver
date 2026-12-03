from pathlib import Path
# Cinematic camera, ship travel, Ranger separation and decompression effects patch
root=Path("/tmp/source/EstegamatSpace-v28/app/src/main/java/com/endurance/space")
p=root/"SpaceRenderer.java"; s=p.read_text()
s=s.replace("    private float launchProgress=0;\n","    private float launchProgress=0;\n    private boolean traveling=false, separatingScouts=false;\n    private float travelProgress=0f, separationProgress=0f;\n")
s=s.replace("    private float emergencyFall=0f, emergencyFallSpeed=0f, explosionFlash=0f;\n","    private float emergencyFall=0f, emergencyFallSpeed=0f, explosionFlash=0f;\n    private float explosionAge=0f;\n")
s=s.replace("            scoutX[0]=0f; scoutY[0]=2.9f; scoutZ[0]=-.8f;\n            scoutX[1]=0f; scoutY[1]=-2.9f; scoutZ[1]=-.8f;\n","            separatingScouts=true; separationProgress=0f;\n            scoutX[0]=0f; scoutY[0]=1.15f; scoutZ[0]=-1.15f;\n            scoutX[1]=0f; scoutY[1]=-1.15f; scoutZ[1]=-1.15f;\n")
s=s.replace("            float d=(float)Math.sqrt(dx*dx+dz*dz);\n            if(d>0.0001f && d<nearestPlanetDistance){\n                nearestPlanetDistance=d;","            float planetDistance=(float)Math.sqrt(dx*dx+dz*dz);\n            if(planetDistance>0.0001f && planetDistance<nearestPlanetDistance){\n                nearestPlanetDistance=planetDistance;")
s=s.replace("explosionFlash=2.2f;","explosionFlash=3.5f; explosionAge=0f;")
s=s.replace("    public synchronized void setDestination(int d){destination=d;landing=false;launching=false;moveX=moveY=moveZ=0;distance=(d==19?30:d==20?10:12);}\n    public synchronized void launch(){landing=false;if(destination==-1){launching=true;launchProgress=0;}else{destination=-1;launching=true;launchProgress=0;}}","""    public synchronized void setDestination(int d){
        if(d!=destination){destination=d;traveling=(d!=-1);travelProgress=0f;}
        landing=false;launching=false;moveX=moveY=moveZ=0;distance=(d==19?30:d==20?10:12);
    }
    public synchronized void launch(){landing=false;traveling=false;destination=-1;launching=true;launchProgress=0;distance=17;yaw=0;pitch=7;}
""")
helper="""    private float pTravel(float p){return p*(2f-p);}
    private void drawExplosionAt(float x,float y,float z,float t){
        if(explosionFlash<=0f)return;
        float age=explosionAge, expand=Math.min(1.8f,.35f+age*2.4f);
        float pulse=.82f+(float)Math.abs(Math.sin(t*24f))*.35f;
        draw(sphere,x,y,z,.48f*expand*pulse,.42f*expand*pulse,.48f*expand*pulse,1f,.30f,.035f,0);
        draw(sphere,x,y,z,.30f*expand,.28f*expand,.30f*expand,1f,.78f,.18f,0);
        for(int i=0;i<10;i++){float a=(float)(i*Math.PI*2/10.0)+age*1.7f,r=.45f+Math.min(2.6f,age*2.1f)+(i%3)*.16f;
            float sx=x+(float)Math.cos(a)*r,sy=y+(float)Math.sin(a)*r*.72f,sz=z+(float)Math.sin(a*1.7f)*r*.45f;
            float size=Math.max(.045f,.16f-age*.025f);draw(sphere,sx,sy,sz,size,size,size,1f,(i%2==0)?.28f:.55f,.06f,0);}
        if(age<1.1f){float smoke=.55f+age*.42f;
            draw(sphere,x-.22f,y+.35f,z,.36f*smoke,.30f*smoke,.34f*smoke,.42f,.39f,.37f,0);
            draw(sphere,x+.24f,y+.48f,z-.12f,.29f*smoke,.34f*smoke,.30f*smoke,.50f,.46f,.42f,0);}
    }
    private float scoutSpread(int i){
        float target=i==0?2.9f:-2.9f,start=i==0?1.15f:-1.15f;
        float q=separatingScouts?Math.min(1f,separationProgress):1f;q=q*q*(3f-2f*q);
        return start+(target-start)*q;
    }
"""
s=s.replace("    private void drawLaunchSite(float t){",helper+"    private void drawLaunchSite(float t){")
s=s.replace("        if(cabinDestroyed && explosionFlash>0f){float q=.8f+(float)Math.abs(Math.sin(t*22))*.35f;draw(sphere,0,shipY+.20f,-.1f+.22f,.34f*q,.30f*q,.34f*q,1f,.22f,.035f,0);}","        if(cabinDestroyed && explosionFlash>0f)drawExplosionAt(0,shipY+.20f,-.1f+.22f,t);")
s=s.replace("if(scoutsSeparated){drawScoutAt(scoutX[0],shipY+scoutY[0],scoutZ[0],.55f,t*22,t,0);drawScoutAt(scoutX[1],shipY+scoutY[1],scoutZ[1],.55f,-t*22,t,1);}","if(scoutsSeparated){drawScoutAt(scoutX[0],shipY+scoutSpread(0),scoutZ[0],.55f,t*22,t,0);drawScoutAt(scoutX[1],shipY+scoutSpread(1),scoutZ[1],.55f,-t*22,t,1);}")
s=s.replace("        if(launching){launchProgress+=dt*.22f;if(launchProgress>1.25f)launching=false;}\n","        if(launching){launchProgress+=dt*.22f;if(launchProgress>1.25f)launching=false;}\n        if(traveling){travelProgress=Math.min(1f,travelProgress+dt/7f);if(travelProgress>=1f)traveling=false;}\n        if(separatingScouts){separationProgress=Math.min(1f,separationProgress+dt/1.8f);for(int i=0;i<2;i++)scoutY[i]=scoutSpread(i);if(separationProgress>=1f){separatingScouts=false;scoutY[0]=2.9f;scoutY[1]=-2.9f;}}\n")
s=s.replace("            explosionFlash=Math.max(0f,explosionFlash-dt);","            if(explosionFlash>0f){explosionFlash=Math.max(0f,explosionFlash-dt);explosionAge+=dt;}")
old="""        synchronized(this){if(landing){Matrix.setLookAtM(view,0,0,5.2f,23f,0,3.0f,0,0,1,0);}else{double y=Math.toRadians(yaw),p=Math.toRadians(pitch);float cx=moveX+(float)(Math.sin(y)*Math.cos(p)*distance),cy=moveY+(float)(Math.sin(p)*distance),cz=moveZ+(float)(Math.cos(y)*Math.cos(p)*distance);Matrix.setLookAtM(view,0,cx,cy,cz,moveX,moveY,moveZ,0,1,0);}}"""
new="""        synchronized(this){
            if(landing)Matrix.setLookAtM(view,0,0,5.2f,23f,0,3f,0,0,1,0);
            else{double y=Math.toRadians(yaw),p=Math.toRadians(pitch);float targetY=moveY;
                if(cabinDestroyed && !fallImpacted)targetY=(destination==-1?-.45f+Math.min(launchProgress,1f)*18f:1.1f)-emergencyFall;
                else if(destination==-1 && (launching || launchProgress>0f))targetY=-.45f+Math.min(launchProgress,1f)*18f;
                float cx=moveX+(float)(Math.sin(y)*Math.cos(p)*distance),cy=targetY+(float)(Math.sin(p)*distance),cz=moveZ+(float)(Math.cos(y)*Math.cos(p)*distance);
                Matrix.setLookAtM(view,0,cx,cy,cz,moveX,targetY,moveZ,0,1,0);}
        }"""
if old not in s: print("CAMERA PATTERN NOT FOUND")
s=s.replace(old,new)
old="""                drawEnduranceAt((float)Math.sin(t*.55)*2,1.1f-emergencyFall,(float)Math.cos(t*.55)*2,.52f,t*12,t);
                if(cabinDestroyed && explosionFlash>0f)draw(sphere,0,1.30f-emergencyFall,.22f,.34f,.30f,.34f,1f,.18f,.025f,0);
                if(scoutsSeparated){
                    float enduranceY=1.1f-emergencyFall;
                    for(int i=0;i<2;i++){
                        if(i==rescueAttachedIndex)drawScoutAt(0f,enduranceY-2.9f,-.8f,.36f,0,t,i);
                        else drawScoutAt(scoutX[i],enduranceY+scoutY[i],scoutZ[i],.36f,i==0?t*30:-t*30,t,i);
                    }
                }else{drawScoutAt(0f,2.25f-emergencyFall,1.5f,.36f,0,t,0);drawScoutAt(0f,-.15f-emergencyFall,1.5f,.36f,0,t,1);}"""
new="""                float shipX=(float)Math.sin(t*.55)*2f,shipY=1.1f-emergencyFall,shipZ=(float)Math.cos(t*.55)*2f;
                if(traveling){float q=travelProgress*pTravel(travelProgress);shipX=-5.5f+7.5f*q;shipY=1.7f-.6f*q;shipZ=10f-7.8f*q;}
                drawEnduranceAt(shipX,shipY,shipZ,.52f,t*12,t);
                if(traveling){float power=.55f+(float)Math.abs(Math.sin(t*18f))*.35f;draw(flame,shipX,shipY-.15f,shipZ-1.15f,.30f*power,.62f*power,.30f,.98f,.48f,.10f,0);}
                if(cabinDestroyed && explosionFlash>0f)drawExplosionAt(shipX,shipY+.20f,shipZ+.22f,t);
                if(scoutsSeparated){for(int i=0;i<2;i++){
                    if(i==rescueAttachedIndex)drawScoutAt(shipX,shipY-2.9f,shipZ-.8f,.36f,0,t,i);
                    else drawScoutAt(shipX+scoutX[i],shipY+scoutSpread(i),shipZ+scoutZ[i],.36f,i==0?t*30:-t*30,t,i);
                }}else{drawScoutAt(shipX,shipY+1.15f,shipZ-1.15f,.36f,0,t,0);drawScoutAt(shipX,shipY-1.15f,shipZ-1.15f,.36f,0,t,1);}"""
if old not in s: print("SHIP BLOCK NOT FOUND")
s=s.replace(old,new)
p.write_text(s)
p=root/"SpaceView.java";v=p.read_text()
if "getNearestPlanetName" not in v:v=v.replace("    public void setDestination(int d){renderer.setDestination(d);}","    public String getNearestPlanetName(){return renderer.getNearestPlanetName();}\n    public void setDestination(int d){renderer.setDestination(d);}")
p.write_text(v)
