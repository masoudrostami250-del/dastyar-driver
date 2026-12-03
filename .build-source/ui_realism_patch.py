from pathlib import Path
import re

root = Path("/tmp/source/EstegamatSpace-v28/app/src/main/java/com/endurance/space")
renderer = root / "SpaceRenderer.java"
s = renderer.read_text()

# The scene is rendered in ship-relative coordinates. Keep the camera aimed at
# the local origin; otherwise the camera follows the world coordinate twice.
s = s.replace(
"""float cx=moveX+(float)(Math.sin(y)*Math.cos(p)*distance);
                float cy=moveY+(float)(Math.sin(p)*distance);
                float cz=moveZ+(float)(Math.cos(y)*Math.cos(p)*distance);
                Matrix.setLookAtM(view,0,cx,cy,cz,moveX,moveY,moveZ,0,1,0);""",
"""float cx=(float)(Math.sin(y)*Math.cos(p)*distance);
                float cy=(float)(Math.sin(p)*distance);
                float cz=(float)(Math.cos(y)*Math.cos(p)*distance);
                Matrix.setLookAtM(view,0,cx,cy,cz,0f,0f,0f,0,1,0);""")
# The landing view is also local to the current ship position.
s = s.replace(
"Matrix.setLookAtM(view,0,moveX,moveY+5.2f,moveZ+15f,moveX,moveY+3.0f,moveZ,0,1,0);",
"Matrix.setLookAtM(view,0,0,5.2f,15f,0,3.0f,0,0,1,0);")

# Load real starfield and solar-disc maps in addition to the existing planet maps.
s = s.replace("private final int[] planetTextures=new int[10];",
              "private final int[] planetTextures=new int[12];")
s = s.replace(
"loadPlanetTexture(9,R.drawable.planet_neptune);",
"loadPlanetTexture(9,R.drawable.planet_neptune);\n        loadPlanetTexture(10,R.drawable.space_stars);\n        loadPlanetTexture(11,R.drawable.planet_sun);")

# Skybox textures are emission maps; do not darken them with the planet lighting model.
s = s.replace("GLES20.glUniform1f(useTextureHandle,textured?1f:0f);",
"""GLES20.glUniform1f(useTextureHandle,textured?((activeTexture==10 || activeTexture==11)?2f:1f):0f);""")
s = s.replace(
"gl_FragColor=vec4(base*diffuse,uColor.a);",
"gl_FragColor=vec4(uUseTexture>1.5?base:base*diffuse,uColor.a);")

# Render the real star panorama around the player before drawing the nearby objects.
if "private void drawSpaceSkybox()" not in s:
    anchor = "    private int shader(int type,String src)"
    sky = """    private void drawSpaceSkybox(){
        activeTexture=10;
        GLES20.glDepthMask(false);
        GLES20.glDisable(GLES20.GL_DEPTH_TEST);
        draw(sphere,moveX,moveY,moveZ,105f,105f,105f,1f,1f,1f,0f);
        GLES20.glEnable(GLES20.GL_DEPTH_TEST);
        GLES20.glDepthMask(true);
        activeTexture=0;
    }
"""
    if anchor not in s: raise SystemExit("shader insertion point not found")
    s = s.replace(anchor, sky + anchor)

s = s.replace(
"GLES20.glUseProgram(program);\n        if(landing){",
"GLES20.glUseProgram(program);\n        if(!landing) drawSpaceSkybox();\n        if(landing){")

# The Sun must use its photographic map instead of stacked flat-colour spheres.
a = s.find("    private void drawSun(float t){")
b = s.find("    private void drawMoonLike(", a)
if a < 0 or b < 0: raise SystemExit("drawSun function not found")
sun = """    private void drawSun(float t){
        activeTexture=11;
        draw(sphere,0,0,0,2.25f,2.25f,2.25f,1f,1f,1f,t*1.8f);
        activeTexture=0;
        // A restrained corona, rather than a second opaque cartoon sphere.
        for(int i=0;i<8;i++){
            double a=t*.22+i*Math.PI/4;
            draw(flame,(float)Math.cos(a)*2.18f,(float)Math.sin(a)*2.18f,0,
                 .09f,.25f,.09f,1f,.58f,.20f,(float)(a*57.3));
        }
    }
"""
s = s[:a] + sun + s[b:]

# Planet surface maps must be drawn directly on the globe, not hidden under
# additional coloured spheres and latitude bands.
a = s.find("    private void drawPlanet(int id,float t){")
b = s.find("    private void drawNeptuneSystem(float t){", a)
if a < 0 or b < 0: raise SystemExit("drawPlanet function not found")
planet = """    private void drawPlanet(int id,float t){
        int texture=0;
        float radius=1f,spin=1f;
        switch(id){
            case 1: texture=1; radius=1.05f; spin=.12f; break;      // Mercury
            case 2: texture=2; radius=1.45f; spin=.06f; break;      // Venus
            case 3: texture=4; radius=1.25f; spin=.18f; break;      // Moon
            case 4: texture=5; radius=1.35f; spin=.28f; break;      // Mars
            case 5: texture=6; radius=2.0f; spin=1.5f; break;       // Jupiter
            case 7: texture=9; radius=1.72f; spin=1.1f; break;      // Neptune
            case 8: texture=4; radius=.92f; spin=.12f; break;
            case 9: texture=4; radius=.48f; spin=.12f; break;
            case 10: texture=4; radius=.68f; spin=.12f; break;
            case 11: texture=4; radius=.40f; spin=.12f; break;
            case 12: texture=4; radius=.36f; spin=.12f; break;
            case 13: texture=4; radius=.34f; spin=.12f; break;
            case 14: texture=4; radius=.28f; spin=.12f; break;
            case 15: texture=4; radius=.25f; spin=.12f; break;
            case 16: texture=4; radius=.22f; spin=.12f; break;
            case 17: texture=4; radius=1.0f; spin=.08f; break;     // Pluto map approximation
            case 18: texture=4; radius=.62f; spin=.10f; break;     // Charon map approximation
            default: radius=1f; break;
        }
        activeTexture=texture;
        draw(sphere,0,0,0,radius,radius,radius,1f,1f,1f,t*spin);
        activeTexture=0;
    }
    private void drawEarth(float t){
        activeTexture=3;
        draw(sphere,0,0,0,2.0f,2.0f,2.0f,1f,1f,1f,t*.08f);
        activeTexture=0;
    }
"""
s = s[:a] + planet + s[b:]

# Saturn receives the true globe map; retain its rings and orbiting moons.
a = s.find("    private void drawSaturnSystem(float t){")
b = s.find("    // Scout craft:", a)
if a < 0 or b < 0: raise SystemExit("drawSaturnSystem function not found")
saturn = """    private void drawSaturnSystem(float t){
        activeTexture=7;
        draw(sphere,0,0,0,2f,2f,2f,1f,1f,1f,t*.16f);
        activeTexture=0;
        draw(ringOuter,0,0,0,1,1,1,.62f,.57f,.48f,t*1.4f);
        draw(ringInner,0,.015f,0,1,1,1,.82f,.75f,.63f,t*1.4f);
        draw(ringGap,0,.025f,0,1,1,1,.16f,.14f,.12f,t*1.4f);
        float panA=t*.95f, daphA=t*.72f+1.4f;
        draw(sphere,(float)Math.cos(panA)*2.48f,.045f,(float)Math.sin(panA)*2.48f,
             .105f,.105f,.105f,.60f,.58f,.52f,t*25);
        draw(sphere,(float)Math.cos(daphA)*2.58f,.055f,(float)Math.sin(daphA)*2.58f,
             .085f,.085f,.085f,.68f,.65f,.58f,-t*18);
        draw(sphere,-4.6f,1f,1.3f,.25f,.25f,.25f,.72f,.76f,.80f,t*12);
    }
"""
s = s[:a] + saturn + s[b:]

# A separate Earth destination uses the installed Earth day map (destination 25).
if "else if(destination==25){drawEarth(t);}" not in s:
    s = s.replace("else if(destination==20){drawBlackHole(t);}",
                  "else if(destination==20){drawBlackHole(t);}\n            else if(destination==25){drawEarth(t);}")

# Replace the simple ring-and-box mothership with a detailed modular station
# matching the supplied circular Endurance reference.
a = s.find("    private void drawEnduranceAt(float x,float y,float z,float scale,float spin,float t){")
b = s.find("\n\n\n    // Stylized black-hole scene", a)
if a < 0 or b < 0: raise SystemExit("Endurance model function not found")
endurance = """    private void drawEnduranceAt(float x,float y,float z,float scale,float spin,float t){
        // Main structural wheel, inner race and metallic outer rim.
        draw(ring,x,y,z,scale,scale*.105f,scale,.48f,.52f,.56f,spin);
        draw(ringInner,x,y,z,scale*.98f,scale*.12f,scale*.98f,.25f,.29f,.33f,spin);
        draw(ringOuter,x,y,z,scale*1.035f,scale*.10f,scale*1.035f,.63f,.67f,.70f,spin);

        // Central docking hub, axial spine and the forward command section.
        draw(nozzle,x,y,z-.76f*scale,.62f*scale,.62f*scale,.72f*scale,.30f,.34f,.38f,spin);
        draw(box,x,y,z-.18f*scale,.20f*scale,.20f*scale,1.55f*scale,.48f,.52f,.56f,spin);
        draw(box,x,y+.10f*scale,z+.88f*scale,.30f*scale,.19f*scale,.34f*scale,.38f,.43f,.48f,spin);
        draw(box,x,y+.20f*scale,z+1.12f*scale,.24f*scale,.12f*scale,.08f*scale,.055f,.14f,.19f,spin);
        draw(sphere,x,y,z+1.34f*scale,.12f*scale,.12f*scale,.12f*scale,.45f,.52f,.58f,spin);
        draw(sphere,x,y,z-.99f*scale,.22f*scale,.22f*scale,.22f*scale,.76f,.79f,.82f,spin);

        // Twelve separate pressure modules on radial trusses, not simple dots.
        for(int i=0;i<12;i++){
            float angle=(float)(i*Math.PI/6.0)+spin*(float)Math.PI/180f;
            float ca=(float)Math.cos(angle), sa=(float)Math.sin(angle);
            float px=x+ca*2.52f*scale, pz=z+sa*2.52f*scale;
            float rot=-i*30f+spin;
            // Twin struts and a dark mounting collar.
            draw(box,x+ca*1.77f*scale,y,pz-sa*.75f*scale,
                 .78f*scale,.045f*scale,.055f*scale,.30f,.34f,.38f,rot);
            draw(box,px,y,pz,.60f*scale,.23f*scale,.43f*scale,.68f,.71f,.73f,rot);
            // Faceted module roof and darker service panels.
            draw(box,px,y+.205f*scale,pz,.49f*scale,.035f*scale,.34f*scale,.43f,.48f,.52f,rot);
            draw(box,px,y+.245f*scale,pz,.36f*scale,.018f*scale,.25f*scale,.11f,.19f,.26f,rot);
            // Two small dark observation/service windows on the module face.
            draw(box,px-ca*.13f*scale,y+.035f*scale,pz+sa*.225f*scale,
                 .105f*scale,.065f*scale,.022f*scale,.035f,.105f,.145f,rot);
            draw(box,px+ca*.13f*scale,y+.035f*scale,pz+sa*.225f*scale,
                 .105f*scale,.065f*scale,.022f*scale,.045f,.13f,.17f,rot);
            // End caps and docking joints.
            draw(sphere,px-ca*.53f*scale,y,pz-sa*.53f*scale,
                 .085f*scale,.085f*scale,.085f*scale,.32f,.36f,.40f,spin);
            draw(sphere,px+ca*.53f*scale,y,pz+sa*.53f*scale,
                 .085f*scale,.085f*scale,.085f*scale,.32f,.36f,.40f,spin);
        }

        // Two pairs of radiator panels around the central spine.
        for(int side=-1;side<=1;side+=2){
            draw(box,x+side*.52f*scale,y-.10f*scale,z-.53f*scale,
                 .47f*scale,.025f*scale,.48f*scale,.12f,.20f,.28f,spin);
            for(int k=-3;k<=3;k++){
                draw(box,x+side*(.52f+k*.085f)*scale,y-.065f*scale,z-.53f*scale,
                     .010f*scale,.008f*scale,.43f*scale,.34f,.43f,.50f,spin);
            }
            draw(nozzle,x+side*.20f*scale,y-.02f*scale,z-1.10f*scale,
                 .30f*scale,.30f*scale,.36f*scale,.28f,.31f,.35f,spin);
        }
        if(enduranceRetro>0f) drawRetroFlames(x,y,z,scale,t,4,0f);
    }"""
s = s[:a] + endurance + s[b:]

renderer.write_text(s)

# Rebuild the activity layout: compact horizontally-scrollable controls and a
# floating zoom pad that always stays over the 3D viewport.
main = r'''package com.endurance.space;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.media.MediaPlayer;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.widget.*;
import android.text.InputType;
import android.text.TextUtils;
import android.widget.FrameLayout;

public class MainActivity extends Activity {
    private static final int PICK_AUDIO = 702;
    private SpaceView space;
    private TextView status;
    private MediaPlayer musicPlayer;
    private SharedPreferences musicPrefs;
    private Uri selectedMusic;
    private Button musicToggle;
    private boolean musicPaused = false;

    private int dp(float value){
        return (int)(value*getResources().getDisplayMetrics().density+.5f);
    }
    private GradientDrawable buttonBackground(int color){
        GradientDrawable bg=new GradientDrawable();
        bg.setColor(color);
        bg.setCornerRadius(dp(6));
        bg.setStroke(dp(1),0x66546B83);
        return bg;
    }
    private Button button(String text){
        Button b=new Button(this);
        b.setText(text);
        b.setTextSize(8);
        b.setTextColor(Color.WHITE);
        b.setAllCaps(false);
        b.setSingleLine(true);
        b.setEllipsize(TextUtils.TruncateAt.END);
        b.setGravity(Gravity.CENTER);
        b.setMinWidth(0);
        b.setMinimumWidth(0);
        b.setMinHeight(dp(32));
        b.setMinimumHeight(dp(32));
        b.setPadding(dp(3),0,dp(3),0);
        b.setBackground(buttonBackground(0xFF14243B));
        return b;
    }
    private void addFixed(LinearLayout row,String label,int width,Runnable action){
        Button b=button(label);
        b.setOnClickListener(v->action.run());
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(dp(width),dp(34));
        lp.setMargins(dp(2),dp(1),dp(2),dp(1));
        row.addView(b,lp);
    }
    private HorizontalScrollView scrollRow(LinearLayout root,LinearLayout row,int height){
        HorizontalScrollView scroll=new HorizontalScrollView(this);
        scroll.setHorizontalScrollBarEnabled(false);
        scroll.setVerticalScrollBarEnabled(false);
        scroll.setFillViewport(false);
        scroll.setBackgroundColor(0xEE091426);
        scroll.addView(row,new HorizontalScrollView.LayoutParams(-2,-1));
        root.addView(scroll,new LinearLayout.LayoutParams(-1,dp(height)));
        return scroll;
    }
    private interface TouchAction { void onAction(boolean active); }
    private void setTouchAction(Button b,TouchAction action){
        b.setOnTouchListener((v,e)->{
            if(e.getAction()==MotionEvent.ACTION_DOWN){action.onAction(true);return true;}
            if(e.getAction()==MotionEvent.ACTION_UP || e.getAction()==MotionEvent.ACTION_CANCEL){
                action.onAction(false);return true;
            }
            return true;
        });
    }

    @Override public void onCreate(Bundle b){
        super.onCreate(b);
        musicPrefs=getSharedPreferences("music_settings",MODE_PRIVATE);
        String savedMusic=musicPrefs.getString("selected_audio_uri",null);
        if(savedMusic!=null)selectedMusic=Uri.parse(savedMusic);
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);

        LinearLayout root=new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(0xFF020612);

        // The game view now owns the remaining space; zoom buttons float over it.
        FrameLayout gameFrame=new FrameLayout(this);
        space=new SpaceView(this);
        space.setZOrderMediaOverlay(true);
        gameFrame.addView(space,new FrameLayout.LayoutParams(-1,-1));

        LinearLayout zoomPad=new LinearLayout(this);
        zoomPad.setOrientation(LinearLayout.VERTICAL);
        zoomPad.setGravity(Gravity.CENTER);
        zoomPad.setPadding(dp(2),dp(2),dp(2),dp(2));
        zoomPad.setBackground(buttonBackground(0xB8101B2A));
        Button zoomIn=button("+");
        Button zoomOut=button("−");
        zoomIn.setTextSize(14);
        zoomOut.setTextSize(14);
        zoomIn.setBackground(buttonBackground(0xCC182A40));
        zoomOut.setBackground(buttonBackground(0xCC182A40));
        zoomPad.addView(zoomIn,new LinearLayout.LayoutParams(dp(34),dp(34)));
        View gap=new View(this);
        zoomPad.addView(gap,new LinearLayout.LayoutParams(1,dp(3)));
        zoomPad.addView(zoomOut,new LinearLayout.LayoutParams(dp(34),dp(34)));
        zoomIn.setOnClickListener(v->space.setCameraZoom(-1.5f));
        zoomOut.setOnClickListener(v->space.setCameraZoom(1.5f));
        FrameLayout.LayoutParams zoomLp=new FrameLayout.LayoutParams(
            dp(40),dp(76),Gravity.RIGHT|Gravity.TOP);
        zoomLp.setMargins(0,dp(10),dp(10),0);
        gameFrame.addView(zoomPad,zoomLp);
        root.addView(gameFrame,new LinearLayout.LayoutParams(-1,0,1f));

        // Destination selector: compact buttons in a horizontal strip.
        LinearLayout destinations=new LinearLayout(this);
        destinations.setGravity(Gravity.CENTER_VERTICAL);
        String[] names={
            "خورشید","عطارد","زهره","ماه","مریخ","مشتری","زحل","نپتون",
            "تریتون","نریید","پروتئوس","لاريسا","گالاتئا","دسپینا","تالاسا",
            "نایاد","هیپوکمپ","پلوتو","شارون","آندرومدا","سیاه‌چاله",
            "کهکشان مثلث","کهکشان گرداب","کهکشان کلاه‌مکزیکی","ابر ماژلانی","زمین"
        };
        for(int i=0;i<names.length;i++){
            final int destination=i;
            addFixed(destinations,names[i],78,()->{
                space.setDestination(destination);
                status.setText("مقصد انتخاب شد: "+names[destination]);
            });
        }
        scrollRow(root,destinations,36);

        // Mission actions; horizontally scrollable so they cannot squash the viewport.
        LinearLayout mission=new LinearLayout(this);
        mission.setGravity(Gravity.CENTER_VERTICAL);
        addFixed(mission,"پرتاب",88,()->{space.launch();status.setText("پرتاب آغاز شد");});
        addFixed(mission,"جداسازی / اتصال",112,()->{
            if(!space.areScoutsSeparated()){
                String code=space.detachScouts();
                new android.app.AlertDialog.Builder(this).setTitle("کد اتصال")
                    .setMessage("کد این نوبت: "+code+"\nبرای اتصال دوباره همین کد را وارد کن.")
                    .setPositiveButton("باشه",(d,w)->{}).show();
                status.setText("رنجرها جدا شدند؛ کد اتصال صادر شد");
            }else{
                EditText codeInput=new EditText(this);
                codeInput.setInputType(InputType.TYPE_CLASS_NUMBER);
                codeInput.setHint("کد ۴ رقمی");
                new android.app.AlertDialog.Builder(this).setTitle("اتصال رنجرها")
                    .setView(codeInput)
                    .setPositiveButton("بررسی",(d,w)->{
                        String code=codeInput.getText().toString().trim();
                        status.setText(space.dockScouts(code)?"اتصال انجام شد":"کد یا موقعیت صحیح نیست");
                    }).setNegativeButton("لغو",null).show();
            }
        });
        addFixed(mission,"بازگشت و فرود",112,()->{
            space.startLanding();status.setText("بازگشت و فرود آغاز شد");
        });
        addFixed(mission,"فشارزدایی",98,()->{
            space.decompressCabin();
            status.setText("فشارزدایی انجام شد؛ مقصد سقوط: "+space.getNearestPlanetName());
        });
        addFixed(mission,"نجات",82,()->{
            status.setText(space.synchronizeAndRescue()?"عملیات نجات آغاز شد":
                "برای نجات، رنجر را زیر استقامت و با سرعت کم نزدیک کن");
        });
        scrollRow(root,mission,36);

        LinearLayout musicRow=new LinearLayout(this);
        musicRow.setGravity(Gravity.CENTER);
        musicRow.setPadding(dp(2),0,dp(2),0);
        Button addMusic=button("افزودن موزیک");
        addMusic.setOnClickListener(v->{
            Intent pick=new Intent(Intent.ACTION_OPEN_DOCUMENT);
            pick.addCategory(Intent.CATEGORY_OPENABLE);
            pick.setType("audio/*");
            pick.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION|Intent.FLAG_GRANT_PERSISTABLE_URI_PERMISSION);
            startActivityForResult(pick,PICK_AUDIO);
        });
        musicRow.addView(addMusic,new LinearLayout.LayoutParams(0,dp(34),1f));
        musicToggle=button("توقف موزیک");
        musicToggle.setOnClickListener(v->{
            if(musicPlayer==null){startMusic();}
            else if(musicPlayer.isPlaying()){
                musicPlayer.pause();musicPaused=true;musicToggle.setText("پخش موزیک");
            }else{
                try{musicPlayer.start();musicPaused=false;musicToggle.setText("توقف موزیک");}
                catch(Exception e){startMusic();}
            }
        });
        musicRow.addView(musicToggle,new LinearLayout.LayoutParams(0,dp(34),1f));
        root.addView(musicRow,new LinearLayout.LayoutParams(-1,dp(36)));
        startMusic();

        // Craft selection and propulsion remain small and scroll in one strip.
        LinearLayout craftRow=new LinearLayout(this);
        craftRow.setGravity(Gravity.CENTER_VERTICAL);
        addFixed(craftRow,"استقامت",88,()->{space.selectCraft(0);status.setText("کنترل استقامت");});
        addFixed(craftRow,"رنجر ۱",88,()->{space.selectCraft(1);status.setText("کنترل رنجر ۱");});
        addFixed(craftRow,"رنجر ۲",88,()->{space.selectCraft(2);status.setText("کنترل رنجر ۲");});
        Button thrust=button("رانشگر اصلی");
        setTouchAction(thrust,active->{space.setForwardThrust(active);status.setText(active?"رانشگر اصلی فعال":"رانشگر اصلی متوقف");});
        LinearLayout.LayoutParams thrustLp=new LinearLayout.LayoutParams(dp(100),dp(34));
        thrustLp.setMargins(dp(2),dp(1),dp(2),dp(1));
        craftRow.addView(thrust,thrustLp);
        addFixed(craftRow,"رانشگر معکوس",112,()->{space.reverseThrust();status.setText("ترمز معکوس فعال شد");});
        scrollRow(root,craftRow,36);

        // Direction controls use press-and-hold acceleration, not one-step jumps.
        LinearLayout directions=new LinearLayout(this);
        directions.setGravity(Gravity.CENTER_VERTICAL);
        addMove(directions,"چپ",-1f,0f,0f);
        addMove(directions,"راست",1f,0f,0f);
        addMove(directions,"بالا",0f,1f,0f);
        addMove(directions,"پایین",0f,-1f,0f);
        addMove(directions,"جلو",0f,0f,-1f);
        addMove(directions,"عقب",0f,0f,1f);
        scrollRow(root,directions,36);

        Button warp=button("رانش بین‌کهکشانی — نگه‌دار");
        setTouchAction(warp,active->{
            space.setWarpDrive(active);
            status.setText(active?"رانش بین‌کهکشانی فعال است":"رانش بین‌کهکشانی متوقف شد");
        });
        LinearLayout warpRow=new LinearLayout(this);
        warpRow.setPadding(dp(2),0,dp(2),0);
        warpRow.addView(warp,new LinearLayout.LayoutParams(-1,dp(32)));
        root.addView(warpRow,new LinearLayout.LayoutParams(-1,dp(34)));

        status=new TextView(this);
        status.setTextColor(0xFFE0E8F0);
        status.setTextSize(8);
        status.setSingleLine(true);
        status.setGravity(Gravity.CENTER);
        status.setPadding(dp(3),0,dp(3),0);
        status.setText("استقامت | برای حرکت، جهت را نگه دار؛ برای زوم از + و − استفاده کن");
        root.addView(status,new LinearLayout.LayoutParams(-1,dp(20)));

        setContentView(root);
    }

    private void addMove(LinearLayout row,String label,float x,float y,float z){
        Button b=button(label);
        setTouchAction(b,active->space.setMoveThrust(x,y,z,active));
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(dp(56),dp(34));
        lp.setMargins(dp(2),dp(1),dp(2),dp(1));
        row.addView(b,lp);
    }

    @Override protected void onActivityResult(int requestCode,int resultCode,Intent data){
        super.onActivityResult(requestCode,resultCode,data);
        if(requestCode==PICK_AUDIO&&resultCode==RESULT_OK&&data!=null&&data.getData()!=null){
            Uri uri=data.getData();
            try{getContentResolver().takePersistableUriPermission(uri,Intent.FLAG_GRANT_READ_URI_PERMISSION);}
            catch(Exception ignored){}
            selectedMusic=uri;
            musicPrefs.edit().putString("selected_audio_uri",uri.toString()).apply();
            startMusic();
            if(status!=null)status.setText("موزیک دلخواه ذخیره شد");
        }
    }
    private void startMusic(){
        releaseMusic();
        if(selectedMusic==null){if(musicToggle!=null)musicToggle.setText("پخش موزیک");return;}
        try{
            musicPlayer=new MediaPlayer();
            musicPlayer.setAudioStreamType(android.media.AudioManager.STREAM_MUSIC);
            musicPlayer.setDataSource(this,selectedMusic);
            musicPlayer.setLooping(true);
            musicPlayer.setVolume(.55f,.55f);
            musicPlayer.setOnPreparedListener(mp->{
                mp.start();musicPaused=false;
                if(musicToggle!=null)musicToggle.setText("توقف موزیک");
            });
            musicPlayer.setOnErrorListener((mp,what,extra)->{
                releaseMusic();
                if(musicToggle!=null)musicToggle.setText("پخش موزیک");
                return true;
            });
            musicPlayer.prepareAsync();
        }catch(Exception e){
            releaseMusic();
            if(musicToggle!=null)musicToggle.setText("پخش موزیک");
            if(status!=null)status.setText("پخش این فایل ممکن نشد");
        }
    }
    private void releaseMusic(){
        if(musicPlayer!=null){
            try{musicPlayer.stop();}catch(Exception ignored){}
            try{musicPlayer.release();}catch(Exception ignored){}
            musicPlayer=null;
        }
    }
    @Override protected void onPause(){
        super.onPause();
        if(musicPlayer!=null&&musicPlayer.isPlaying()){musicPlayer.pause();musicPaused=true;}
    }
    @Override protected void onResume(){
        super.onResume();
        if(musicPaused&&musicPlayer!=null){
            try{musicPlayer.start();musicPaused=false;}
            catch(Exception ignored){startMusic();}
        }
    }
    @Override protected void onDestroy(){releaseMusic();super.onDestroy();}
}
'''
(root / "MainActivity.java").write_text(main)

p = root / "SpaceView.java"
v = p.read_text()
v = v.replace("renderer.setCameraZoom(delta);","renderer.setCameraZoom(delta);") # keep existing API, fail below if absent
if "public void setCameraZoom(float delta)" not in v:
    v = v.replace("public void setWarpDrive(boolean active){renderer.setWarpDrive(active);}",
                  "public void setWarpDrive(boolean active){renderer.setWarpDrive(active);}\n    public void setCameraZoom(float delta){renderer.setCameraZoom(delta);}")
if "public void setMoveThrust(float x,float y,float z,boolean active)" not in v:
    v = v.replace("public void setForwardThrust(boolean active){renderer.setForwardThrust(active);}",
                  "public void setForwardThrust(boolean active){renderer.setForwardThrust(active);}\n    public void setMoveThrust(float x,float y,float z,boolean active){renderer.setMoveThrust(x,y,z,active);}")
p.write_text(v)

# build trigger: compact controls, corrected camera, textured space skybox
