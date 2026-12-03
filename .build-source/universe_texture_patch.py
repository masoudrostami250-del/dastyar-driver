from pathlib import Path
import re
root=Path("/tmp/source/EstegamatSpace-v28/app/src/main/java/com/endurance/space")
p=root/"SpaceRenderer.java"
s=p.read_text()

# Textured, lit 3D planets using equirectangular maps downloaded during the build.
s=s.replace("import android.opengl.GLES20;","import android.opengl.GLES20;\nimport android.content.Context;\nimport android.graphics.Bitmap;\nimport android.graphics.BitmapFactory;\nimport android.opengl.GLUtils;")
s=s.replace("private int program, position, colorHandle, matrixHandle, surfaceHandle;",
"""private int program, position, colorHandle, matrixHandle, surfaceHandle;
    private int textureHandle, useTextureHandle;
    private final int[] planetTextures=new int[10];
    private int activeTexture=0;
    private final Context appContext;""")
if "public SpaceRenderer(Context context)" not in s:
    s=s.replace("    private static class Mesh", "    public SpaceRenderer(Context context){appContext=context.getApplicationContext();}\n    private static class Mesh")

# Remove movement limits. Direction buttons apply continuous acceleration while held.
s=s.replace("private float cameraX=0f, cameraY=0f, cameraZ=0f;\n    private boolean forwardHeld=false;",
"""private float cameraX=0f, cameraY=0f, cameraZ=0f;
    private float heldMoveX=0f, heldMoveY=0f, heldMoveZ=0f;
    private boolean warpHeld=false;
    private boolean forwardHeld=false;""")
s=s.replace("shipVX=clamp(shipVX+x*1.35f,-5f,5f);\n            shipVY=clamp(shipVY+y*1.35f,-5f,5f);\n            shipVZ=clamp(shipVZ+z*1.35f,-5f,5f);",
"""shipVX+=x*1.35f;
            shipVY+=y*1.35f;
            shipVZ+=z*1.35f;""")
s=s.replace("public synchronized void setForwardThrust(boolean active){forwardHeld=active;if(active)forwardFlame=.25f;}",
"""public synchronized void setForwardThrust(boolean active){forwardHeld=active;if(active)forwardFlame=.25f;}
    public synchronized void setMoveThrust(float x,float y,float z,boolean active){
        if(active){heldMoveX=x;heldMoveY=y;heldMoveZ=z;}
        else if(heldMoveX==x && heldMoveY==y && heldMoveZ==z){heldMoveX=heldMoveY=heldMoveZ=0f;}
    }
    public synchronized void setWarpDrive(boolean active){warpHeld=active;}""")
s=s.replace("shipVX=clamp(shipVX+(float)Math.sin(a)*1.7f*dt,-5f,5f);\n                shipVZ=clamp(shipVZ-(float)Math.cos(a)*1.7f*dt,-5f,5f);",
"""float thrustPower=warpHeld?220f:8f;
                shipVX+=(float)Math.sin(a)*thrustPower*dt;
                shipVZ-=(float)Math.cos(a)*thrustPower*dt;""")
s=s.replace("moveX=clamp(moveX+shipVX*dt,-250,250);\n            moveY=clamp(moveY+shipVY*dt,-250,250);\n            moveZ=clamp(moveZ+shipVZ*dt,-250,250);",
"""float strafePower=warpHeld?220f:8f;
            shipVX+=heldMoveX*strafePower*dt;
            shipVY+=heldMoveY*strafePower*dt;
            shipVZ+=heldMoveZ*strafePower*dt;
            moveX+=shipVX*dt;
            moveY+=shipVY*dt;
            moveZ+=shipVZ*dt;""")
s=s.replace("float drift=(float)Math.pow(.9995f,dt*60f);","float drift=(float)Math.pow(.999995f,dt*60f);")
s=s.replace("scoutX[i]=clamp(scoutX[i]+scoutVX[i]*dt,-18,18);\n                    scoutY[i]=clamp(scoutY[i]+scoutVY[i]*dt,-12,12);\n                    scoutZ[i]=clamp(scoutZ[i]+scoutVZ[i]*dt,-18,18);",
"""scoutX[i]+=scoutVX[i]*dt;
                    scoutY[i]+=scoutVY[i]*dt;
                    scoutZ[i]+=scoutVZ[i]*dt;""")

# Render the player at the local origin; all scene geometry moves relative to the ship.
s=re.sub(r"Matrix\.setIdentityM\(model,0\);Matrix\.translateM\(model,0,x,y,z\);",
         "Matrix.setIdentityM(model,0);Matrix.translateM(model,0,x-moveX,y-moveY,z-moveZ);",s)
s=s.replace("Matrix.setIdentityM(model,0);Matrix.translateM(model,0,x+ox,y,z+1.08f*scale);",
            "Matrix.setIdentityM(model,0);Matrix.translateM(model,0,x+ox-moveX,y-moveY,z+1.08f*scale-moveZ);")
# The camera is now always close to the ship, regardless of its accumulated world coordinates.
s=re.sub(r"synchronized\(this\)\{if\(landing\).*?Matrix\.setLookAtM\(view,0,cx,cy,cz, cameraX,cameraY,cameraZ,0,1,0\);\}\}",
"""synchronized(this){
            if(landing){Matrix.setLookAtM(view,0,moveX,moveY+5.2f,moveZ+15f,moveX,moveY+3.0f,moveZ,0,1,0);}
            else{
                double y=Math.toRadians(yaw),p=Math.toRadians(pitch);
                float cx=(float)(Math.sin(y)*Math.cos(p)*distance);
                float cy=(float)(Math.sin(p)*distance);
                float cz=(float)(Math.cos(y)*Math.cos(p)*distance);
                Matrix.setLookAtM(view,0,cx,cy,cz,moveX,moveY,moveZ,0,1,0);
            }
        }}""",s)
# Alternative match for the exact camera block used by the current realism patch.
s=re.sub(r"synchronized\(this\)\{if\(landing\)\{Matrix\.setLookAtM\(view,0,0,5\.2f,15f,0,3\.0f,0,0,1,0\);\}else\{.*?Matrix\.setLookAtM\(view,0,cx,cy,cz,cameraX,cameraY,cameraZ,0,1,0\);\s*\}\}",
"""synchronized(this){
            if(landing){Matrix.setLookAtM(view,0,0,5.2f,15f,0,3.0f,0,0,1,0);}
            else{double y=Math.toRadians(yaw),p=Math.toRadians(pitch);
                float cx=(float)(Math.sin(y)*Math.cos(p)*distance),cy=(float)(Math.sin(p)*distance),cz=(float)(Math.cos(y)*Math.cos(p)*distance);
                Matrix.setLookAtM(view,0,cx,cy,cz,0,0,0,0,1,0);}
        }""",s)

# Real texture shader. UVs are calculated from the sphere's vertex positions.
vs='''String vs="attribute vec4 aPosition; uniform mat4 uMVP; varying vec3 vLocal; varying vec2 vUV; void main(){vec3 n=normalize(aPosition.xyz);vLocal=n;vUV=vec2(atan(n.z,n.x)*0.15915494+0.5,asin(clamp(n.y,-1.0,1.0))*0.31830989+0.5);gl_Position=uMVP*aPosition;gl_PointSize=2.0;}";'''
fs='''String fs="precision mediump float; uniform vec4 uColor; uniform float uSurface; uniform float uUseTexture; uniform sampler2D uTexture; varying vec3 vLocal; varying vec2 vUV; void main(){vec3 n=normalize(vLocal);vec3 light=normalize(vec3(-0.48,0.62,0.72));float diffuse=0.20+0.80*max(dot(n,light),0.0);vec3 base=uColor.rgb;if(uUseTexture>0.5){base=texture2D(uTexture,vUV).rgb;}else{float grain=sin(vLocal.x*91.0+sin(vLocal.y*47.0))*sin(vLocal.z*73.0+vLocal.y*29.0);base*=1.0+uSurface*0.12*grain;}gl_FragColor=vec4(base*diffuse,uColor.a);}";'''
s=re.sub(r'String vs="[^"]*";\s*String fs="[^"]*";',vs+"\n        "+fs,s,count=1)
s=s.replace('surfaceHandle=GLES20.glGetUniformLocation(program,"uSurface");',
'''surfaceHandle=GLES20.glGetUniformLocation(program,"uSurface");
        textureHandle=GLES20.glGetUniformLocation(program,"uTexture");
        useTextureHandle=GLES20.glGetUniformLocation(program,"uUseTexture");''')
# Texture binding in the shared draw method; only spherical bodies receive a map.
s=s.replace("GLES20.glUniform1f(surfaceHandle,mesh==sphere?1.0f:0.22f);GLES20.glEnableVertexAttribArray(position);",
"""GLES20.glUniform1f(surfaceHandle,mesh==sphere?1.0f:0.22f);
        boolean textured=mesh==sphere && activeTexture>0 && activeTexture<planetTextures.length && planetTextures[activeTexture]!=0;
        GLES20.glUniform1f(useTextureHandle,textured?1f:0f);
        if(textured){GLES20.glActiveTexture(GLES20.GL_TEXTURE0);GLES20.glBindTexture(GLES20.GL_TEXTURE_2D,planetTextures[activeTexture]);GLES20.glUniform1i(textureHandle,0);}
        GLES20.glEnableVertexAttribArray(position);""")
# Load local image maps once on the GL thread.
loader='''
    private void loadPlanetTexture(int index,int resourceId){
        Bitmap bitmap=BitmapFactory.decodeResource(appContext.getResources(),resourceId);
        if(bitmap==null)return;
        int[] id=new int[1];GLES20.glGenTextures(1,id,0);planetTextures[index]=id[0];
        GLES20.glBindTexture(GLES20.GL_TEXTURE_2D,id[0]);
        GLES20.glTexParameteri(GLES20.GL_TEXTURE_2D,GLES20.GL_TEXTURE_MIN_FILTER,GLES20.GL_LINEAR_MIPMAP_LINEAR);
        GLES20.glTexParameteri(GLES20.GL_TEXTURE_2D,GLES20.GL_TEXTURE_MAG_FILTER,GLES20.GL_LINEAR);
        GLES20.glTexParameteri(GLES20.GL_TEXTURE_2D,GLES20.GL_TEXTURE_WRAP_S,GLES20.GL_REPEAT);
        GLES20.glTexParameteri(GLES20.GL_TEXTURE_2D,GLES20.GL_TEXTURE_WRAP_T,GLES20.GL_CLAMP_TO_EDGE);
        GLUtils.texImage2D(GLES20.GL_TEXTURE_2D,0,bitmap,0);GLES20.glGenerateMipmap(GLES20.GL_TEXTURE_2D);bitmap.recycle();
    }
'''
if "private void loadPlanetTexture" not in s:
    s=s.replace("    private int shader(int type,String src)",loader+"\n    private int shader(int type,String src)")
# Use texture IDs: 1 Mercury, 2 Venus, 3 Earth (for moon fallback map), 4 Moon, 5 Mars, 6 Jupiter, 7 Saturn, 8 Uranus, 9 Neptune.
s=s.replace("sphere=makeSphere(48,64);","""sphere=makeSphere(64,96);
        loadPlanetTexture(1,R.drawable.planet_mercury);
        loadPlanetTexture(2,R.drawable.planet_venus);
        loadPlanetTexture(3,R.drawable.planet_earth);
        loadPlanetTexture(4,R.drawable.planet_moon);
        loadPlanetTexture(5,R.drawable.planet_mars);
        loadPlanetTexture(6,R.drawable.planet_jupiter);
        loadPlanetTexture(7,R.drawable.planet_saturn);
        loadPlanetTexture(8,R.drawable.planet_uranus);
        loadPlanetTexture(9,R.drawable.planet_neptune);""")
# Texture selection per planetary body.
s=s.replace("private void drawPlanet(int id,float t){\n        switch(id){",
"""private void drawPlanet(int id,float t){
        activeTexture=(id==1?1:id==2?2:id==3?4:id==4?5:id==5?6:id==6?7:id==7?9:(id>=8&&id<=16)?4:0);
        switch(id){""")
s=s.replace("        }\n    }\n    private void drawNeptuneSystem(float t){",
            "        }\n        activeTexture=0;\n    }\n    private void drawNeptuneSystem(float t){",1)
s=s.replace("private void drawSaturnSystem(float t){\n        draw(sphere", "private void drawSaturnSystem(float t){\n        activeTexture=7;\n        draw(sphere")
s=s.replace("draw(sphere,-4.6f,1.0f,1.3f,.25f,.25f,.25f,.65f,.72f,.78f,t*12);\n    }",
            "draw(sphere,-4.6f,1.0f,1.3f,.25f,.25f,.25f,.65f,.72f,.78f,t*12);\n        activeTexture=0;\n    }")

# Keep the Andromeda-like and additional galaxy destinations, and let the scene move away from the ship.
s=s.replace("else if(destination==19){","else if(destination==19 || destination==21 || destination==22 || destination==23 || destination==24){")
s=s.replace("Matrix.setIdentityM(galaxyModel,0);\n                Matrix.rotateM(galaxyModel,0,18f,1,0,0);",
"""Matrix.setIdentityM(galaxyModel,0);
                Matrix.translateM(galaxyModel,0,-moveX,-moveY,-moveZ);
                Matrix.rotateM(galaxyModel,0,18f,1,0,0);""")
# No hidden position cap remains in the movement integration.
s=s.replace("moveX=clamp(moveX+shipVX*dt,-250,250);","moveX+=shipVX*dt;")
s=s.replace("moveY=clamp(moveY+shipVY*dt,-250,250);","moveY+=shipVY*dt;")
s=s.replace("moveZ=clamp(moveZ+shipVZ*dt,-250,250);","moveZ+=shipVZ*dt;")

p.write_text(s)

# Correct the follow camera: the previous build left the camera at world origin,
# so Endurance moved out of frame instead of remaining visible during flight.
s=p.read_text()
old="""synchronized(this){
            if(landing){Matrix.setLookAtM(view,0,0,5.2f,15f,0,3.0f,0,0,1,0);}
            else{double y=Math.toRadians(yaw),p=Math.toRadians(pitch);
                float cx=(float)(Math.sin(y)*Math.cos(p)*distance),cy=(float)(Math.sin(p)*distance),cz=(float)(Math.cos(y)*Math.cos(p)*distance);
                Matrix.setLookAtM(view,0,cx,cy,cz,0,0,0,0,1,0);}
        }"""
new="""synchronized(this){
            if(landing){Matrix.setLookAtM(view,0,moveX,moveY+5.2f,moveZ+15f,moveX,moveY+3.0f,moveZ,0,1,0);}
            else{double y=Math.toRadians(yaw),p=Math.toRadians(pitch);
                float cx=moveX+(float)(Math.sin(y)*Math.cos(p)*distance);
                float cy=moveY+(float)(Math.sin(p)*distance);
                float cz=moveZ+(float)(Math.cos(y)*Math.cos(p)*distance);
                Matrix.setLookAtM(view,0,cx,cy,cz,moveX,moveY,moveZ,0,1,0);}
        }"""
if old not in s: print("camera block exact match not found")
else: s=s.replace(old,new)
# Small camera zoom API; positive delta zooms out, negative zooms in.
if "setCameraZoom(float delta)" not in s:
    s=s.replace("    public synchronized void setWarpDrive(boolean active){warpHeld=active;}",
"""    public synchronized void setWarpDrive(boolean active){warpHeld=active;}
    public synchronized void setCameraZoom(float delta){distance=clamp(distance+delta,3.0f,35.0f);}""")
p.write_text(s)

# Expose zoom through SpaceView.
p=root/"SpaceView.java"; v=p.read_text()
if "setCameraZoom(float delta)" not in v:
    v=v.replace("public void setWarpDrive(boolean active){renderer.setWarpDrive(active);}",
                "public void setWarpDrive(boolean active){renderer.setWarpDrive(active);}\n    public void setCameraZoom(float delta){renderer.setCameraZoom(delta);}")
p.write_text(v)

# Compact + / - zoom buttons.
p=root/"MainActivity.java"; m=p.read_text()
marker='  warpRow.addView(warp,new LinearLayout.LayoutParams(-1,-2));root.addView(warpRow);'
if 'Button zoomIn=button("+")' not in m:
    m=m.replace(marker,marker+'''
  LinearLayout zoomRow=new LinearLayout(this);zoomRow.setGravity(Gravity.RIGHT|Gravity.CENTER_VERTICAL);
  Button zoomOut=button("−");Button zoomIn=button("+");
  zoomOut.setTextSize(15);zoomIn.setTextSize(15);
  zoomOut.setMinWidth(42);zoomIn.setMinWidth(42);
  zoomOut.setOnClickListener(v->{space.setCameraZoom(1.0f);});
  zoomIn.setOnClickListener(v->{space.setCameraZoom(-1.0f);});
  zoomRow.addView(zoomOut,new LinearLayout.LayoutParams(42,38));
  zoomRow.addView(zoomIn,new LinearLayout.LayoutParams(42,38));
  root.addView(zoomRow);
''')
p.write_text(m)

# Pass application context to renderer and expose held thrust/warp controls.
p=root/"SpaceView.java"; v=p.read_text()
v=v.replace("renderer=new SpaceRenderer();","renderer=new SpaceRenderer(c);")
v=v.replace("public void setForwardThrust(boolean active){renderer.setForwardThrust(active);}",
"""public void setForwardThrust(boolean active){renderer.setForwardThrust(active);}
    public void setMoveThrust(float x,float y,float z,boolean active){renderer.setMoveThrust(x,y,z,active);}
    public void setWarpDrive(boolean active){renderer.setWarpDrive(active);}""")
p.write_text(v)

# Replace tap-to-nudge arrows with press-and-hold continuous translation; add a warp control.
p=root/"MainActivity.java"; m=p.read_text()
m=m.replace('String[] names={"خورشید","عطارد","زهره","ماه","مریخ","مشتری","زحل","نپتون","تریتون","نریید","پروتئوس","لاريسا","گالاتئا","دسپینا","تالاسا","نایاد","هیپوکمپ","پلوتو","شارون","آندرومدا","سیاه‌چاله"};',
'''String[] names={"خورشید","عطارد","زهره","ماه","مریخ","مشتری","زحل","نپتون","تریتون","نریید","پروتئوس","لاريسا","گالاتئا","دسپینا","تالاسا","نایاد","هیپوکمپ","پلوتو","شارون","آندرومدا","سیاه‌چاله","کهکشان مثلث","کهکشان گرداب","کهکشان کلاه‌مکزیکی","ابر ماژلانی"};''')
m=m.replace('private void addMove(LinearLayout row,String label,float x,float y,float z){Button b=button(label);b.setOnClickListener(v->{space.move(x,y,z);status.setText("حرکت سفینه‌ها و دوربین: "+label);});row.addView(b,new LinearLayout.LayoutParams(0,-2,1));}',
'''private void addMove(LinearLayout row,String label,float x,float y,float z){
  Button b=button(label);
  b.setOnTouchListener((v,e)->{
   if(e.getAction()==android.view.MotionEvent.ACTION_DOWN){space.setMoveThrust(x,y,z,true);status.setText("رانش جهت "+label+" فعال است");return true;}
   if(e.getAction()==android.view.MotionEvent.ACTION_UP||e.getAction()==android.view.MotionEvent.ACTION_CANCEL){space.setMoveThrust(x,y,z,false);status.setText("رانش جهت "+label+" متوقف شد");return true;}
   return true;
  });
  row.addView(b,new LinearLayout.LayoutParams(0,-2,1));
}''')
marker='  root.addView(controls);\n'
m=m.replace(marker,marker+'''  LinearLayout warpRow=new LinearLayout(this);warpRow.setGravity(Gravity.CENTER);warpRow.setBackgroundColor(Color.rgb(4,10,24));
  Button warp=button("رانش بین‌کهکشانی (نگه‌دار)");
  warp.setOnTouchListener((v,e)->{
   if(e.getAction()==android.view.MotionEvent.ACTION_DOWN){space.setWarpDrive(true);status.setText("رانش بین‌کهکشانی فعال است؛ جهت حرکت را هم نگه دار");return true;}
   if(e.getAction()==android.view.MotionEvent.ACTION_UP||e.getAction()==android.view.MotionEvent.ACTION_CANCEL){space.setWarpDrive(false);status.setText("رانش بین‌کهکشانی متوقف شد");return true;}
   return true;
  });
  warpRow.addView(warp,new LinearLayout.LayoutParams(-1,-2));root.addView(warpRow);
''')
p.write_text(m)

# Include attribution for the downloaded CC BY 4.0 planet maps.

# build trigger

# rerun after moving attribution file

# trigger corrected assets build
