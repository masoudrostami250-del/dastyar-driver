from pathlib import Path
root=Path("/tmp/source/EstegamatSpace-v28/app/src/main/java/com/endurance/space")
p=root/"SpaceRenderer.java"; s=p.read_text()
s=s.replace("private int program, position, colorHandle, matrixHandle;","private int program, position, colorHandle, matrixHandle, surfaceHandle;")
nl=chr(10)
s=s.replace("private float launchProgress=0;","private float launchProgress=0;"+nl+"    private int pendingDestination=-1;"+nl+"    private boolean traveling=false;"+nl+"    private float travelTimer=0f;"+nl+"    private float forwardThrust=0f;"+nl+"    private float shipVX=0f, shipVY=0f, shipVZ=0f;")
s=s.replace("public synchronized void setDestination(int d){destination=d;landing=false;launching=false;moveX=moveY=moveZ=0;distance=(d==19?30:d==20?10:12);}","public synchronized void setDestination(int d){if(d==destination&&!traveling)return;pendingDestination=d;travelTimer=0f;traveling=true;landing=false;launching=false;moveX=moveY=moveZ=0;distance=(d==19?30:d==20?10:12);}")
s=s.replace("private float launchProgress=0;","private float launchProgress=0;\n    private float forwardThrust=0f;\n    private float shipVX=0f, shipVY=0f, shipVZ=0f;")
s=s.replace("public synchronized void zoom(float z){distance=Math.max(3f,Math.min(65f,distance+z));}","""public synchronized void zoom(float z){distance=Math.max(3f,Math.min(65f,distance+z));}
    public synchronized void forwardThrust(){
        if(controlledCraft==0){forwardThrust=1.8f;double a=Math.toRadians(yaw);shipVX+=(float)Math.sin(a)*1.25f;shipVZ-=(float)Math.cos(a)*1.25f;}
        else {int i=controlledCraft-1;double a=Math.toRadians(yaw);scoutVX[i]+=(float)Math.sin(a)*.9f;scoutVZ[i]-=(float)Math.cos(a)*.9f;}
    }""")
old='''String vs="attribute vec4 aPosition; uniform mat4 uMVP; void main(){gl_Position=uMVP*aPosition;gl_PointSize=2.0;}";
        String fs="precision mediump float; uniform vec4 uColor; void main(){gl_FragColor=uColor;}";'''
new='''String vs="attribute vec4 aPosition; uniform mat4 uMVP; varying vec3 vLocal; void main(){vLocal=aPosition.xyz;gl_Position=uMVP*aPosition;gl_PointSize=2.0;}";
        String fs="precision mediump float; uniform vec4 uColor; uniform float uSurface; varying vec3 vLocal; void main(){vec3 n=normalize(vLocal);vec3 light=normalize(vec3(-0.48,0.62,0.72));float diffuse=0.24+0.76*max(dot(n,light),0.0);float grain=sin(vLocal.x*91.0+sin(vLocal.y*47.0))*sin(vLocal.z*73.0+vLocal.y*29.0);float bands=sin(vLocal.y*34.0+sin(vLocal.x*9.0)*2.0);float cloud=0.5+0.5*sin(vLocal.x*17.0+sin(vLocal.z*13.0)*3.0+vLocal.y*7.0);vec3 tex=uColor.rgb;tex*=1.0+uSurface*(0.10*grain+0.10*bands+0.07*(cloud-0.5));float rim=pow(1.0-max(dot(n,vec3(0.0,0.0,1.0)),0.0),2.0);vec3 lit=tex*diffuse+uSurface*vec3(0.035,0.055,0.085)*rim;gl_FragColor=vec4(lit,uColor.a);}";'''
if old not in s: print("shader pattern missing")
s=s.replace(old,new)
s=s.replace('colorHandle=GLES20.glGetUniformLocation(program,"uColor");','colorHandle=GLES20.glGetUniformLocation(program,"uColor");surfaceHandle=GLES20.glGetUniformLocation(program,"uSurface");')
s=s.replace('GLES20.glUniform4f(colorHandle,r,g,b,1);GLES20.glEnableVertexAttribArray(position);','GLES20.glUniform4f(colorHandle,r,g,b,1);GLES20.glUniform1f(surfaceHandle,mesh==sphere?1.0f:0.22f);GLES20.glEnableVertexAttribArray(position);')
s=s.replace("sphere=makeSphere(18,24);","sphere=makeSphere(48,64);")
s=s.replace("if(enduranceRetro>0f) drawRetroFlames(x,y,z,scale,t,4,0f);","""if(enduranceRetro>0f) drawRetroFlames(x,y,z,scale,t,4,0f);
        if(forwardThrust>0f){float pulse=.72f+(float)Math.abs(Math.sin(t*21f))*.42f;draw(flame,x,y,z+1.05f*scale,.24f*scale*pulse,.24f*scale*pulse,1.25f*scale*pulse,1f,.48f,.12f,180);draw(flame,x,y,z+1.02f*scale,.12f*scale,.12f*scale,.86f*scale,1f,.88f,.56f,180);}""")
s=s.replace("GLES20.glClearColor(.38f,.62f,.82f,1);","GLES20.glClearColor(.004f,.008f,.022f,1);")
old='''drawEnduranceAt((float)Math.sin(t*.55)*2,1.1f-emergencyFall,(float)Math.cos(t*.55)*2,.52f,t*12,t);
                if(cabinDestroyed && explosionFlash>0f)draw(sphere,0,1.30f-emergencyFall,.22f,.34f,.30f,.34f,1f,.18f,.025f,0);
                if(scoutsSeparated){
                    float enduranceY=1.1f-emergencyFall;
                    for(int i=0;i<2;i++){
                        if(i==rescueAttachedIndex)drawScoutAt(0f,enduranceY-2.9f,-.8f,.36f,0,t,i);
                        else drawScoutAt(scoutX[i],enduranceY+scoutY[i],scoutZ[i],.36f,i==0?t*30:-t*30,t,i);
                    }
                }else{drawScoutAt(0f,2.25f-emergencyFall,1.5f,.36f,0,t,0);drawScoutAt(0f,-.15f-emergencyFall,1.5f,.36f,0,t,1);}'''
new='''float ex=moveX,ey=moveY+1.1f-emergencyFall,ez=moveZ;
                drawEnduranceAt(ex,ey,ez,.62f,t*12,t);
                if(cabinDestroyed && explosionFlash>0f){float q=.8f+(float)Math.abs(Math.sin(t*22))*.35f;draw(sphere,ex,ey+.20f,ez+.22f,.34f*q,.30f*q,.34f*q,1f,.18f,.025f,0);}
                if(scoutsSeparated){for(int i=0;i<2;i++){if(i==rescueAttachedIndex)drawScoutAt(ex,ey-2.9f,ez-.8f,.40f,0,t,i);else drawScoutAt(ex+scoutX[i],ey+scoutY[i],ez+scoutZ[i],.40f,i==0?t*30:-t*30,t,i);}}
                else{drawScoutAt(ex,ey+1.15f,ez-1.15f,.42f,0,t,0);drawScoutAt(ex,ey-1.15f,ez-1.15f,.42f,0,t,1);}'''
if old not in s: print("destination craft block missing")
s=s.replace(old,new)
s=s.replace("float shipY=-.45f+rise-(cabinDestroyed?emergencyFall:0f);\n        drawEnduranceAt(0,shipY,-.1f,.95f,t*7,t);","float shipY=-.45f+rise+moveY-(cabinDestroyed?emergencyFall:0f);\n        drawEnduranceAt(moveX,shipY,moveZ-.1f,.95f,t*7,t);")
s=s.replace("if(launching&&launchProgress<1.25f){","if((launching&&launchProgress<1.25f)||forwardThrust>0f){")
s=s.replace("draw(flame,0,shipY-1.0f,-.1f,","draw(flame,moveX,shipY-1.0f,moveZ-.1f,").replace("draw(flame,0,shipY-1.1f,-.1f,","draw(flame,moveX,shipY-1.1f,moveZ-.1f,")
s=s.replace("if(scoutsSeparated){drawScoutAt(scoutX[0],shipY+scoutY[0],scoutZ[0],.55f,t*22,t,0);drawScoutAt(scoutX[1],shipY+scoutY[1],scoutZ[1],.55f,-t*22,t,1);}else{drawScoutAt(0f,shipY+1.15f,-1.15f,.42f,0,t,0);drawScoutAt(0f,shipY-1.15f,-1.15f,.42f,0,t,1);}","if(scoutsSeparated){drawScoutAt(moveX+scoutX[0],shipY+scoutY[0],moveZ+scoutZ[0],.55f,t*22,t,0);drawScoutAt(moveX+scoutX[1],shipY+scoutY[1],moveZ+scoutZ[1],.55f,-t*22,t,1);}else{drawScoutAt(moveX,shipY+1.15f,moveZ-1.15f,.42f,0,t,0);drawScoutAt(moveX,shipY-1.15f,moveZ-1.15f,.42f,0,t,1);}")
s=s.replace("enduranceRetro=Math.max(0f,enduranceRetro-dt);","enduranceRetro=Math.max(0f,enduranceRetro-dt);forwardThrust=Math.max(0f,forwardThrust-dt);moveX=clamp(moveX+shipVX*dt,-25,25);moveY=clamp(moveY+shipVY*dt,-25,25);moveZ=clamp(moveZ+shipVZ*dt,-25,25);float drag=(float)Math.pow(.985,dt*60f);shipVX*=drag;shipVY*=drag;shipVZ*=drag;")
# Keep the camera attached to the rising ship instead of leaving it on the launch pad.
s=s.replace("float cx=moveX+(float)(Math.sin(y)*Math.cos(p)*distance),cy=moveY+(float)(Math.sin(p)*distance),cz=moveZ+(float)(Math.cos(y)*Math.cos(p)*distance);Matrix.setLookAtM(view,0,cx,cy,cz,moveX,moveY,moveZ,0,1,0);","float targetY=moveY;if(destination==-1 && (launching||launchProgress>0f))targetY+=-.45f+Math.min(launchProgress,1f)*18f;if(cabinDestroyed)targetY+=1.1f-emergencyFall;float cx=moveX+(float)(Math.sin(y)*Math.cos(p)*distance),cy=targetY+(float)(Math.sin(p)*distance),cz=moveZ+(float)(Math.cos(y)*Math.cos(p)*distance);Matrix.setLookAtM(view,0,cx,cy,cz,moveX,targetY,moveZ,0,1,0);")

s=s.replace("        if(launching){launchProgress+=dt*.22f;if(launchProgress>1.25f)launching=false;}","        if(launching){launchProgress+=dt*.22f;if(launchProgress>1.25f)launching=false;}"+chr(10)+"        if(traveling){travelTimer+=dt;if(travelTimer>=4.5f){destination=pendingDestination;traveling=false;travelTimer=0f;moveX=moveY=moveZ=0;}}")
s=s.replace("        else if(destination==-1){drawLaunchSite(t);}","""        else if(traveling){GLES20.glUniformMatrix4fv(matrixHandle,1,false,vp,0);GLES20.glUniform4f(colorHandle,.82f,.90f,1f,1f);GLES20.glEnableVertexAttribArray(position);GLES20.glVertexAttribPointer(position,3,GLES20.GL_FLOAT,false,0,starBuffer);GLES20.glDrawArrays(GLES20.GL_POINTS,0,800);GLES20.glDisableVertexAttribArray(position);float q=Math.min(1f,travelTimer/4.5f),x=-5.5f+11f*q,z=3.5f-7f*q,pulse=.8f+(float)Math.abs(Math.sin(t*22f))*.35f;drawEnduranceAt(x,0,z,.82f,t*16f,t);draw(flame,x,0,z+1.15f,.34f*pulse,.34f*pulse,2.1f*pulse,1f,.43f,.08f,180);draw(flame,x,0,z+1.12f,.17f,.17f,1.35f,1f,.88f,.58f,180);if(scoutsSeparated){drawScoutAt(x+scoutX[0],scoutY[0],z+scoutZ[0],.42f,t*22f,t,0);drawScoutAt(x+scoutX[1],scoutY[1],z+scoutZ[1],.42f,-t*22f,t,1);}else{drawScoutAt(x,1.15f,z-1.15f,.42f,0,t,0);drawScoutAt(x,-1.15f,z-1.15f,.42f,0,t,1);}}
        else if(destination==-1){drawLaunchSite(t);}""")


s=s.replace("private float launchProgress=0;","private float launchProgress=0;\\n    private int pendingDestination=-1;\\n    private boolean traveling=false;\\n    private float travelTimer=0f;\\n    private float forwardThrust=0f;\\n    private float shipVX=0f, shipVY=0f, shipVZ=0f;")
s=s.replace("public synchronized void setDestination(int d){destination=d;landing=false;launching=false;moveX=moveY=moveZ=0;distance=(d==19?30:d==20?10:12);}","public synchronized void setDestination(int d){if(d==destination&&!traveling)return;pendingDestination=d;travelTimer=0f;traveling=true;landing=false;launching=false;moveX=moveY=moveZ=0;distance=(d==19?30:d==20?10:12);}")

p.write_text(s)
p=root/"SpaceView.java";v=p.read_text();v=v.replace("    public void reverseThrust(){renderer.reverseThrust();}","    public void reverseThrust(){renderer.reverseThrust();}\n    public void forwardThrust(){renderer.forwardThrust();}");p.write_text(v)
p=root/"MainActivity.java";m=p.read_text()
m=m.replace('Button retro=button("رانشگر معکوس / ترمز");retro.setOnClickListener(v->{space.reverseThrust();status.setText("رانشگر معکوس وسیلهٔ انتخاب‌شده فعال شد");});craftRow.addView(retro,new LinearLayout.LayoutParams(0,-2,1));','Button thrust=button("رانشگر اصلی / حرکت رو به جلو");thrust.setOnClickListener(v->{space.forwardThrust();status.setText("رانشگر اصلی وسیلهٔ انتخاب‌شده فعال شد");});craftRow.addView(thrust,new LinearLayout.LayoutParams(0,-2,1));\n  Button retro=button("رانشگر معکوس / ترمز");retro.setOnClickListener(v->{space.reverseThrust();status.setText("رانشگر معکوس وسیلهٔ انتخاب‌شده فعال شد");});craftRow.addView(retro,new LinearLayout.LayoutParams(0,-2,1));')
m=m.replace("استقامت | انتخاب وسیله، حرکت مستقل فرودگرها و رانشگر معکوس","استقامت | کنترل مستقل سفینه‌ها، رانشگر اصلی و معکوس");p.write_text(m)
