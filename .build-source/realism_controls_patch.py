from pathlib import Path
root=Path("/tmp/source/EstegamatSpace-v28/app/src/main/java/com/endurance/space")
p=root/"SpaceRenderer.java"
s=p.read_text()
# Close, stable follow camera and inertial flight model.
s=s.replace("private float yaw=0, pitch=8, distance=17, moveX=0, moveY=0, moveZ=0;",
"""private float yaw=0, pitch=8, distance=8.5f, moveX=0, moveY=0, moveZ=0;
    private float shipVX=0f, shipVY=0f, shipVZ=0f;
    private float cameraX=0f, cameraY=0f, cameraZ=0f;
    private boolean forwardHeld=false;
    private float forwardFlame=0f;""")
s=s.replace("private boolean launching=false, landing=false, scoutsSeparated=false, cockpitMode=false;",
            "private boolean launching=false, landing=false, scoutsSeparated=false;")
# Convert taps into velocity changes; spacecraft keeps drifting smoothly in zero-g.
s=s.replace("""        } else {
            moveX=clamp(moveX+x,-25,25);moveY=clamp(moveY+y,-25,25);moveZ=clamp(moveZ+z,-25,25);
        }""",
"""        } else {
            shipVX=clamp(shipVX+x*1.35f,-5f,5f);
            shipVY=clamp(shipVY+y*1.35f,-5f,5f);
            shipVZ=clamp(shipVZ+z*1.35f,-5f,5f);
        }""")
s=s.replace("public synchronized void selectCraft(int craft){controlledCraft=Math.max(0,Math.min(2,craft));}",
"""public synchronized void selectCraft(int craft){controlledCraft=Math.max(0,Math.min(2,craft));}
    public synchronized void setForwardThrust(boolean active){forwardHeld=active;if(active)forwardFlame=.25f;}""")
s=s.replace("""    public synchronized void reverseThrust(){
        if(controlledCraft==0){enduranceRetro=1.8f;}
        else""",
"""    public synchronized void reverseThrust(){
        if(controlledCraft==0){
            enduranceRetro=1.8f;
            float speed=(float)Math.sqrt(shipVX*shipVX+shipVY*shipVY+shipVZ*shipVZ);
            if(speed>.001f){float reduction=Math.min(speed,1.15f);shipVX-=shipVX/speed*reduction;shipVY-=shipVY/speed*reduction;shipVZ-=shipVZ/speed*reduction;}
        }
        else""")
s=s.replace("public synchronized void setDestination(int d){destination=d;landing=false;launching=false;moveX=moveY=moveZ=0;distance=(d==19?30:d==20?10:12);}",
"""public synchronized void setDestination(int d){destination=d;landing=false;launching=false;forwardHeld=false;moveX=moveY=moveZ=0;shipVX=0;shipVY=0;shipVZ=-.85f;distance=(d==19?14:d==20?9:8.5f);}""")
s=s.replace("public synchronized void launch(){landing=false;if(destination==-1){launching=true;launchProgress=0;}else{destination=-1;launching=true;launchProgress=0;}}",
"""public synchronized void launch(){landing=false;forwardHeld=false;if(destination==-1){launching=true;launchProgress=0;shipVY=.9f;shipVZ=-1.15f;}else{destination=-1;launching=true;launchProgress=0;shipVY=.9f;shipVZ=-1.15f;}}""")
s=s.replace("public synchronized void startLanding(){destination=-1;cockpitMode=false;launching=false;landing=true;landingProgress=0;moveX=moveY=moveZ=0;yaw=0;pitch=7;distance=17;}",
"""public synchronized void startLanding(){destination=-1;launching=false;landing=true;landingProgress=0;moveX=moveY=moveZ=0;shipVX=shipVY=shipVZ=0;yaw=0;pitch=7;distance=8.5f;}""")
s=s.replace("    public synchronized void toggleCockpit(){landing=false;cockpitMode=!cockpitMode; yaw=0f; pitch=5; distance=cockpitMode?4.6f:17f; moveX=moveY=moveZ=0;}\n","")
# Integrate smooth acceleration and inertial drift with frame-rate independent physics.
s=s.replace("""            enduranceRetro=Math.max(0f,enduranceRetro-dt);
            for(int i=0;i<2;i++){""",
"""            enduranceRetro=Math.max(0f,enduranceRetro-dt);
            forwardFlame=Math.max(0f,forwardFlame-dt);
            if(forwardHeld && controlledCraft==0){
                double a=Math.toRadians(yaw);
                shipVX=clamp(shipVX+(float)Math.sin(a)*1.7f*dt,-5f,5f);
                shipVZ=clamp(shipVZ-(float)Math.cos(a)*1.7f*dt,-5f,5f);
                forwardFlame=.18f;
            }
            moveX=clamp(moveX+shipVX*dt,-250,250);
            moveY=clamp(moveY+shipVY*dt,-250,250);
            moveZ=clamp(moveZ+shipVZ*dt,-250,250);
            // Tiny space-drag prevents indefinite speed growth without visible stutter.
            float drift=(float)Math.pow(.9995f,dt*60f);
            shipVX*=drift;shipVY*=drift;shipVZ*=drift;
            for(int i=0;i<2;i++){""")
# Camera tracks the ship with a short smooth lag; keep Endurance large in frame.
s=s.replace("""synchronized(this){if(landing){Matrix.setLookAtM(view,0,0,5.2f,23f,0,3.0f,0,0,1,0);}else{double y=Math.toRadians(yaw),p=Math.toRadians(pitch);float cx=moveX+(float)(Math.sin(y)*Math.cos(p)*distance),cy=moveY+(float)(Math.sin(p)*distance),cz=moveZ+(float)(Math.cos(y)*Math.cos(p)*distance);Matrix.setLookAtM(view,0,cx,cy,cz,moveX,moveY,moveZ,0,1,0);}}""",
"""synchronized(this){if(landing){Matrix.setLookAtM(view,0,0,5.2f,15f,0,3.0f,0,0,1,0);}else{
            float follow=1f-(float)Math.exp(-dt*5.5f);
            cameraX+=(moveX-cameraX)*follow;cameraY+=(moveY-cameraY)*follow;cameraZ+=(moveZ-cameraZ)*follow;
            double y=Math.toRadians(yaw),p=Math.toRadians(pitch);
            float cx=cameraX+(float)(Math.sin(y)*Math.cos(p)*distance);
            float cy=cameraY+(float)(Math.sin(p)*distance);
            float cz=cameraZ+(float)(Math.cos(y)*Math.cos(p)*distance);
            Matrix.setLookAtM(view,0,cx,cy,cz,cameraX,cameraY,cameraZ,0,1,0);
        }}""")
# Remove the unused cockpit scene branch.
s=s.replace("        else if(cockpitMode){drawCockpit(t);}\n","")
# Draw the correct ring-and-module Endurance prominently, with smooth ship motion.
s=s.replace("""drawEnduranceAt((float)Math.sin(t*.55)*2,1.1f-emergencyFall,(float)Math.cos(t*.55)*2,.52f,t*12,t);
                if(cabinDestroyed && explosionFlash>0f)draw(sphere,0,1.30f-emergencyFall,.22f,.34f,.30f,.34f,1f,.18f,.025f,0);
                if(scoutsSeparated){
                    float enduranceY=1.1f-emergencyFall;
                    for(int i=0;i<2;i++){
                        if(i==rescueAttachedIndex)drawScoutAt(0f,enduranceY-2.9f,-.8f,.36f,0,t,i);
                        else drawScoutAt(scoutX[i],enduranceY+scoutY[i],scoutZ[i],.36f,i==0?t*30:-t*30,t,i);
                    }
                }else{drawScoutAt(0f,2.25f-emergencyFall,1.5f,.36f,0,t,0);drawScoutAt(0f,-.15f-emergencyFall,1.5f,.36f,0,t,1);}""",
"""float ex=moveX, ey=moveY+0.35f-emergencyFall, ez=moveZ+2.8f;
                drawEnduranceAt(ex,ey,ez,1.18f,t*5.5f,t);
                if(cabinDestroyed && explosionFlash>0f){float q=.8f+(float)Math.abs(Math.sin(t*22))*.35f;draw(sphere,ex,ey+.20f,ez+.22f,.44f*q,.40f*q,.44f*q,1f,.18f,.025f,0);}
                if(forwardFlame>0f || enduranceRetro>0f) drawRetroFlames(ex,ey,ez,1.18f,t,4,0f);
                if(scoutsSeparated){
                    for(int i=0;i<2;i++){
                        if(i==rescueAttachedIndex)drawScoutAt(ex,ey-2.9f,ez-.8f,.52f,0,t,i);
                        else drawScoutAt(ex+scoutX[i],ey+scoutY[i],ez+scoutZ[i],.52f,i==0?t*12:-t*12,t,i);
                    }
                }else{drawScoutAt(ex,ey+1.75f,ez-1.0f,.52f,0,t,0);drawScoutAt(ex,ey-1.75f,ez-1.0f,.52f,0,t,1);}""")
# Make Endurance prominent on launch pad too.
s=s.replace("float shipY=-.45f+rise-(cabinDestroyed?emergencyFall:0f);\n        drawEnduranceAt(0,shipY,-.1f,.95f,t*7,t);",
"""float shipY=-.45f+rise+moveY-(cabinDestroyed?emergencyFall:0f);
        drawEnduranceAt(moveX,shipY,moveZ-.1f,1.18f,t*5.5f,t);""")
s=s.replace("if(launching&&launchProgress<1.25f){","if((launching&&launchProgress<1.25f)||forwardFlame>0f){")
s=s.replace("draw(flame,0,shipY-1.0f,-.1f,","draw(flame,moveX,shipY-1.0f,moveZ-.1f,")
s=s.replace("draw(flame,0,shipY-1.1f,-.1f,","draw(flame,moveX,shipY-1.1f,moveZ-.1f,")
# Smooth, larger Endurance model matching the supplied ring station: central spine, eight pods, radial struts.
old="""    private void drawEnduranceAt(float x,float y,float z,float scale,float spin,float t){
        draw(ring,x,y,z,scale,scale*.18f,scale,.62f,.66f,.70f,spin);
    }"""
new="""    private void drawEnduranceAt(float x,float y,float z,float scale,float spin,float t){
        // Main rotating habitat ring and dark structural rim.
        draw(ring,x,y,z,scale,scale*.16f,scale,.66f,.69f,.72f,spin);
        draw(ringInner,x,y,z,scale*.88f,scale*.11f,scale*.88f,.28f,.32f,.36f,spin);
        // Central docking hub and long axial spine.
        draw(sphere,x,y,z,.28f*scale,.28f*scale,.28f*scale,.50f,.55f,.60f,spin);
        draw(box,x,y,z-.18f*scale,.13f*scale,.13f*scale,1.38f*scale,.48f,.52f,.56f,spin);
        draw(nozzle,x,y,z-.88f*scale,.42f*scale,.42f*scale,.42f*scale,.30f,.33f,.37f,spin);
        draw(sphere,x,y,z+1.03f*scale,.18f*scale,.18f*scale,.18f*scale,.68f,.72f,.76f,spin);
        // Eight evenly spaced habitation modules and their radial support arms.
        for(int i=0;i<8;i++){
            float a=(float)(i*Math.PI/4.0)+spin*(float)Math.PI/180f;
            float ca=(float)Math.cos(a), sa=(float)Math.sin(a);
            float px=x+ca*.91f*scale, py=y+sa*.91f*scale;
            draw(box,x+ca*.52f*scale,y+sa*.52f*scale,z,.43f*scale,.045f*scale,.055f*scale,.42f,.46f,.50f,-i*45f+spin);
            draw(box,px,py,z,.28f*scale,.17f*scale,.43f*scale,.67f,.70f,.73f,-i*45f+spin);
            draw(box,px,py,z+.31f*scale,.20f*scale,.035f*scale,.20f*scale,.16f,.24f,.31f,-i*45f+spin);
            draw(box,px,py,z-.31f*scale,.20f*scale,.035f*scale,.20f*scale,.23f,.27f,.31f,-i*45f+spin);
            draw(sphere,px,py,z,.09f*scale,.09f*scale,.09f*scale,.34f,.38f,.42f,spin);
        }
        // Twin radiator panels beside the central axis.
        for(int side=-1;side<=1;side+=2){
            draw(box,x+side*.30f*scale,y,z-.56f*scale,.25f*scale,.025f*scale,.40f*scale,.12f,.20f,.28f,spin);
            for(int k=-2;k<=2;k++) draw(box,x+side*(.30f+k*.075f)*scale,y+.035f*scale,z-.56f*scale,.008f*scale,.008f*scale,.36f*scale,.34f,.43f,.50f,spin);
        }
    }"""
if old not in s: print("Endurance model anchor not found")
s=s.replace(old,new)
p.write_text(s)

# Remove the empty cockpit button and its API; forward thruster is a hold control.
p=root/"SpaceView.java"; v=p.read_text()
v=v.replace("    public void toggleCockpit(){renderer.toggleCockpit();}\n","")
v=v.replace("    public void reverseThrust(){renderer.reverseThrust();}",
"""    public void reverseThrust(){renderer.reverseThrust();}
    public void setForwardThrust(boolean active){renderer.setForwardThrust(active);}""")
p.write_text(v)
p=root/"MainActivity.java"; m=p.read_text()
m=m.replace('  Button cockpit=button("نمای کابین / بیرونی");\n  cockpit.setOnClickListener(v->{space.toggleCockpit();status.setText("نمای کابین تغییر کرد؛ مدل خدمه نمایشی است");});\n  mission.addView(cockpit,new LinearLayout.LayoutParams(0,-2,1));\n','')
m=m.replace('  Button retro=button("رانشگر معکوس / ترمز");',
"""  Button thrust=button("رانشگر اصلی");
  thrust.setOnTouchListener((v,e)->{if(e.getAction()==android.view.MotionEvent.ACTION_DOWN){space.setForwardThrust(true);status.setText("رانشگر اصلی فعال است");return true;}if(e.getAction()==android.view.MotionEvent.ACTION_UP||e.getAction()==android.view.MotionEvent.ACTION_CANCEL){space.setForwardThrust(false);status.setText("رانشگر اصلی آزاد شد");return true;}return true;});
  craftRow.addView(thrust,new LinearLayout.LayoutParams(0,-2,1));
  Button retro=button("رانشگر معکوس / ترمز");""")
m=m.replace('استقامت | انتخاب وسیله، حرکت مستقل فرودگرها و رانشگر معکوس','استقامت | پرواز با اینرسی، کنترل رانشگر اصلی و معکوس')
p.write_text(m)

# Retire the obsolete cockpit toggle and remove the old one-tap thruster inserted by the previous patch.
s=s.replace("cockpitMode=false;","")
s=s.replace("    public synchronized void toggleCockpit(){landing=false;cockpitMode=!cockpitMode; yaw=0f; pitch=5; distance=cockpitMode?4.6f:17f; moveX=moveY=moveZ=0;}","")
m=root/"MainActivity.java"; mtxt=m.read_text()
mtxt=mtxt.replace('  Button thrust=button("رانشگر اصلی / حرکت رو به جلو");thrust.setOnClickListener(v->{space.forwardThrust();status.setText("رانشگر اصلی وسیلهٔ انتخاب‌شده فعال شد");});craftRow.addView(thrust,new LinearLayout.LayoutParams(0,-2,1));','')
m.write_text(mtxt)
