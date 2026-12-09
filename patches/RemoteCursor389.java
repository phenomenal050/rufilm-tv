package tv.rufilm.app;

import android.app.Activity;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.os.SystemClock;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Toast;
import android.util.Log;

/** User-controlled pointer. No page scripts, network hooks or simulated autonomous actions. */
final class RemoteCursor389 {
    private final Activity activity;
    private final float density;
    private CursorView overlay;
    private View target;
    private float x,y;
    private boolean active;
    private int suppressUp=-1;
    RemoteCursor389(Activity activity){this.activity=activity;density=activity.getResources().getDisplayMetrics().density;}
    boolean isActive(){return active;}
    void enable(View view){
        if(view==null)return;
        View decor=activity.getWindow().getDecorView();
        if(!(decor instanceof ViewGroup))return;
        active=true;
        overlay=new CursorView(activity);
        ((ViewGroup)decor).addView(overlay,new ViewGroup.LayoutParams(-1,-1));
        target=null;
        updateTarget(view);
        Toast.makeText(activity,"Стрелки — курсор, OK — нажатие, Назад — выход",Toast.LENGTH_LONG).show();
        Log.i("RuFilmTV-DIAG","REMOTE389_ON");
    }
    void disable(){
        active=false;target=null;
        if(overlay!=null){
            if(overlay.getParent() instanceof ViewGroup)((ViewGroup)overlay.getParent()).removeView(overlay);
            overlay=null;
        }
    }
    private void updateTarget(View view){
        if(view==null||overlay==null)return;
        if(target!=view){
            target=view;
            x=Math.max(0,view.getWidth()/2f);
            y=Math.max(0,view.getHeight()/2f);
        }
        x=Math.max(0,Math.min(Math.max(0,view.getWidth()-1),x));
        y=Math.max(0,Math.min(Math.max(0,view.getHeight()-1),y));
        overlay.bringToFront();
        overlay.invalidate();
    }
    boolean handle(KeyEvent event,View view){
        int k=event.getKeyCode();
        if(event.getAction()==KeyEvent.ACTION_UP && k==suppressUp){suppressUp=-1;return true;}
        if(!active||view==null)return false;
        if(k!=KeyEvent.KEYCODE_DPAD_LEFT&&k!=KeyEvent.KEYCODE_DPAD_RIGHT&&
            k!=KeyEvent.KEYCODE_DPAD_UP&&k!=KeyEvent.KEYCODE_DPAD_DOWN&&
            k!=KeyEvent.KEYCODE_DPAD_CENTER&&k!=KeyEvent.KEYCODE_ENTER&&
            k!=KeyEvent.KEYCODE_NUMPAD_ENTER&&k!=KeyEvent.KEYCODE_BACK)return false;
        if(event.getAction()==KeyEvent.ACTION_DOWN){
            updateTarget(view);
            if(k==KeyEvent.KEYCODE_BACK){suppressUp=k;disable();return true;}
            float step=density*(event.getRepeatCount()>5?42:20);
            if(k==KeyEvent.KEYCODE_DPAD_LEFT)x-=step;
            else if(k==KeyEvent.KEYCODE_DPAD_RIGHT)x+=step;
            else if(k==KeyEvent.KEYCODE_DPAD_UP)y-=step;
            else if(k==KeyEvent.KEYCODE_DPAD_DOWN)y+=step;
            else if(event.getRepeatCount()==0)click(view);
            updateTarget(view);
        }
        return true;
    }
    private void click(View view){
        if(view.getWidth()<=0||view.getHeight()<=0||!view.isShown())return;
        long now=SystemClock.uptimeMillis();
        MotionEvent down=MotionEvent.obtain(now,now,MotionEvent.ACTION_DOWN,x,y,0);
        MotionEvent up=MotionEvent.obtain(now,now+1,MotionEvent.ACTION_UP,x,y,0);
        down.setSource(android.view.InputDevice.SOURCE_TOUCHSCREEN);
        up.setSource(android.view.InputDevice.SOURCE_TOUCHSCREEN);
        try{view.dispatchTouchEvent(down);view.dispatchTouchEvent(up);}
        finally{down.recycle();up.recycle();}
    }
    private final class CursorView extends View {
        private final Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG);
        CursorView(Activity a){super(a);setClickable(false);setFocusable(false);setImportantForAccessibility(IMPORTANT_FOR_ACCESSIBILITY_NO);}
        @Override protected void onDraw(Canvas canvas){
            super.onDraw(canvas);
            if(!active||target==null)return;
            int[] t=new int[2],o=new int[2];
            target.getLocationOnScreen(t);getLocationOnScreen(o);
            float px=t[0]-o[0]+x,py=t[1]-o[1]+y;
            paint.setStyle(Paint.Style.FILL);paint.setColor(Color.argb(165,0,0,0));canvas.drawCircle(px,py,12*density,paint);
            paint.setStyle(Paint.Style.STROKE);paint.setStrokeWidth(2*density);paint.setColor(Color.WHITE);canvas.drawCircle(px,py,10*density,paint);
            paint.setStyle(Paint.Style.FILL);paint.setColor(Color.WHITE);canvas.drawCircle(px,py,2*density,paint);
        }
    }
}
