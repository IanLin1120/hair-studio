package com.ian.hairstudio;

import android.Manifest;
import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Canvas;
import android.graphics.ImageFormat;
import android.graphics.Matrix;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.graphics.YuvImage;
import android.graphics.drawable.GradientDrawable;
import android.media.Image;
import android.opengl.GLES11Ext;
import android.opengl.GLES20;
import android.opengl.GLSurfaceView;
import android.os.Build;
import android.os.Bundle;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.speech.tts.TextToSpeech;
import android.view.Gravity;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;

import com.google.ar.core.ArCoreApk;
import com.google.ar.core.Camera;
import com.google.ar.core.CameraConfig;
import com.google.ar.core.CameraConfigFilter;
import com.google.ar.core.Config;
import com.google.ar.core.Coordinates2d;
import com.google.ar.core.Frame;
import com.google.ar.core.Pose;
import com.google.ar.core.Session;
import com.google.ar.core.TrackingFailureReason;
import com.google.ar.core.TrackingState;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.FloatBuffer;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;

import javax.microedition.khronos.egl.EGLConfig;
import javax.microedition.khronos.opengles.GL10;

/**
 * 環繞掃描：用 ARCore 追蹤手機位置，繞著頭部走兩圈（平視、舉高），自動挑清晰的影格。
 * 影格只寫進 App 的快取資料夾，網頁端算完頭模就刪除。
 */
public class ScanActivity extends Activity implements GLSurfaceView.Renderer {
    static final class Shot { float az, el, d, roll, fh, cx, cy; int ring, w, h; double sharp; String file; }

    static final int MAX = 80;
    GLSurfaceView gl;
    Hud hud;
    Button go;
    Session session;
    boolean asked, glReady;
    volatile boolean wantStart, closing;
    float target = 1.2f, tol = 3f;
    boolean say = true, vib = true;
    int amp = 150;
    TextToSpeech tts;
    boolean ttsOk;
    final ExecutorService work = Executors.newSingleThreadExecutor();
    final AtomicInteger busy = new AtomicInteger();
    final List<Shot> shots = Collections.synchronizedList(new ArrayList<Shot>());
    int sensorDeg = 90;

    static File dir(Context c) { File d = new File(c.getCacheDir(), "scan"); d.mkdirs(); return d; }
    static void clear(Context c) { File[] l = dir(c).listFiles(); if (l != null) for (File f : l) f.delete(); }

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        Intent i = getIntent();
        target = i.getFloatExtra("dist", 1.2f); tol = i.getFloatExtra("tol", 3f);
        say = i.getBooleanExtra("say", true); vib = i.getBooleanExtra("vib", true); amp = i.getIntExtra("amp", 150);
        clear(this);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        FrameLayout root = new FrameLayout(this);
        gl = new GLSurfaceView(this);
        gl.setPreserveEGLContextOnPause(true);
        gl.setEGLContextClientVersion(2);
        gl.setEGLConfigChooser(8, 8, 8, 8, 16, 0);
        gl.setRenderer(this);
        gl.setRenderMode(GLSurfaceView.RENDERMODE_CONTINUOUSLY);
        root.addView(gl);
        hud = new Hud(this);
        root.addView(hud);
        LinearLayout row = new LinearLayout(this);
        Button x = btn("關閉", false);
        go = btn("開始", true);
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, dp(52), 1);
        p.setMargins(dp(4), 0, dp(4), 0);
        row.addView(x, p); row.addView(go, p);
        final FrameLayout.LayoutParams rp = new FrameLayout.LayoutParams(-1, -2, Gravity.BOTTOM);
        rp.setMargins(dp(12), 0, dp(12), dp(20));
        root.addView(row, rp);
        setContentView(root);
        final View rowV = row;
        root.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
            @SuppressWarnings("deprecation") @Override public WindowInsets onApplyWindowInsets(View v, WindowInsets in) {
                rp.bottomMargin = dp(20) + in.getSystemWindowInsetBottom(); rowV.setLayoutParams(rp);
                hud.top = in.getSystemWindowInsetTop(); hud.invalidate();
                return in;
            }
        });
        x.setOnClickListener(new View.OnClickListener() { public void onClick(View v) { buzz(12); cancel("CANCEL"); } });
        go.setOnClickListener(new View.OnClickListener() { public void onClick(View v) { buzz(12); if (ring == 0) wantStart = true; else finishScan(); } });
        if (say) tts = new TextToSpeech(this, new TextToSpeech.OnInitListener() { public void onInit(int st) {
            if (st != 0 || tts == null) return;
            int r = tts.setLanguage(Locale.TAIWAN); if (r < 0) r = tts.setLanguage(Locale.CHINESE);
            ttsOk = r >= 0; speak("把頭放進圓圈，按開始");
        } });
    }

    int dp(float v) { return Math.round(v * getResources().getDisplayMetrics().density); }
    Button btn(String t, boolean pri) {
        Button b = new Button(this);
        b.setText(t); b.setAllCaps(false); b.setTextSize(16); b.setTypeface(Typeface.DEFAULT_BOLD); b.setStateListAnimator(null);
        b.setTextColor(pri ? 0xffffffff : 0xfffbf3e4);
        GradientDrawable g = new GradientDrawable();
        g.setCornerRadius(dp(10)); g.setColor(pri ? 0xffa2613a : 0xeb342a1f); g.setStroke(dp(1), pri ? 0xffa2613a : 0x47ffebc8);
        b.setBackground(g);
        return b;
    }

    @Override protected void onResume() {
        super.onResume();
        if (closing) return;
        if (checkSelfPermission(Manifest.permission.CAMERA) != PackageManager.PERMISSION_GRANTED) { requestPermissions(new String[]{Manifest.permission.CAMERA}, 1); return; }
        try {
            if (session == null) {
                if (ArCoreApk.getInstance().requestInstall(this, !asked) == ArCoreApk.InstallStatus.INSTALL_REQUESTED) { asked = true; return; }
                Session s = new Session(this);
                CameraConfigFilter f = new CameraConfigFilter(s).setFacingDirection(CameraConfig.FacingDirection.BACK);
                CameraConfig best = null;
                for (CameraConfig c : s.getSupportedCameraConfigs(f)) if (c.getImageSize().getWidth() <= 1920 && (best == null || c.getImageSize().getWidth() > best.getImageSize().getWidth())) best = c;
                if (best != null) s.setCameraConfig(best);
                Config c = new Config(s);
                c.setUpdateMode(Config.UpdateMode.LATEST_CAMERA_IMAGE).setFocusMode(Config.FocusMode.AUTO).setPlaneFindingMode(Config.PlaneFindingMode.DISABLED).setLightEstimationMode(Config.LightEstimationMode.DISABLED);
                if (s.isDepthModeSupported(Config.DepthMode.AUTOMATIC)) c.setDepthMode(Config.DepthMode.AUTOMATIC);
                s.configure(c);
                try {
                    Integer o = ((android.hardware.camera2.CameraManager) getSystemService(CAMERA_SERVICE)).getCameraCharacteristics(s.getCameraConfig().getCameraId()).get(android.hardware.camera2.CameraCharacteristics.SENSOR_ORIENTATION);
                    if (o != null) sensorDeg = o;
                } catch (Throwable t) { }
                session = s;
            }
            session.resume();
            gl.onResume();
        } catch (com.google.ar.core.exceptions.UnavailableUserDeclinedInstallationException e) { cancel("INSTALL");
        } catch (com.google.ar.core.exceptions.CameraNotAvailableException e) { cancel("CAMERA");
        } catch (Throwable t) { cancel("ERR " + t.getClass().getSimpleName()); }
    }
    @Override public void onRequestPermissionsResult(int q, String[] p, int[] g) { super.onRequestPermissionsResult(q, p, g); if (g.length == 0 || g[0] != PackageManager.PERMISSION_GRANTED) cancel("PERMISSION"); }
    @Override protected void onPause() { super.onPause(); if (tts != null) tts.stop(); if (session != null) { gl.onPause(); session.pause(); } }
    @Override protected void onDestroy() { work.shutdown(); if (tts != null) { tts.shutdown(); tts = null; } if (session != null) { session.close(); session = null; } super.onDestroy(); }
    @SuppressWarnings("deprecation") @Override public void onBackPressed() { cancel("CANCEL"); }

    void cancel(String why) { if (closing) return; closing = true; clear(this); setResult(RESULT_CANCELED, new Intent().putExtra("why", why)); finish(); }
    void finishScan() {
        if (closing) return;
        closing = true; hud.msg = "整理照片中"; hud.ok = true; hud.postInvalidate();
        work.execute(new Runnable() { public void run() {
            final JSONArray a = new JSONArray();
            try { synchronized (shots) { for (Shot s : shots) a.put(new JSONObject().put("n", s.file).put("az", s.az).put("el", s.el).put("d", s.d).put("roll", s.roll).put("fh", s.fh).put("cx", s.cx).put("cy", s.cy).put("ring", s.ring).put("w", s.w).put("h", s.h).put("sharp", Math.round(s.sharp))); } } catch (Exception e) { }
            runOnUiThread(new Runnable() { public void run() { setResult(RESULT_OK, new Intent().putExtra("list", a.toString())); finish(); } });
        } });
    }

    /* ---------- 提示：同時有多個問題只說最重要的一個，兩次至少間隔 1.5 秒 ---------- */
    long lastSay; String lastMsg = "";
    void speak(String t) { if (say && ttsOk && tts != null) tts.speak(t, TextToSpeech.QUEUE_FLUSH, null, "s"); }
    void buzz(int... p) {
        if (!vib || amp <= 0) return;
        try {
            Vibrator v = (Vibrator) getSystemService(VIBRATOR_SERVICE);
            if (p.length == 1) { v.vibrate(VibrationEffect.createOneShot(p[0], v.hasAmplitudeControl() ? amp : -1)); quiet = System.currentTimeMillis() + p[0] + 90; return; }
            long[] t = new long[p.length + 1]; long sum = 0; for (int i = 0; i < p.length; i++) { t[i + 1] = p[i]; sum += p[i]; }
            v.vibrate(VibrationEffect.createWaveform(t, -1)); quiet = System.currentTimeMillis() + sum + 90;
        } catch (Throwable t) { }
    }
    volatile long quiet;   /* 震動期間的影格不採用 */
    void tell(String m, int kind) {
        hud.msg = m; hud.ok = kind == 0; hud.postInvalidate();
        long now = System.currentTimeMillis();
        if (kind == 0) { lastMsg = ""; return; }
        if (now - lastSay < (m.equals(lastMsg) ? 4000 : 1500)) return;
        lastSay = now; lastMsg = m; speak(m);
        if (kind == 1) buzz(24, 90, 24); else if (kind == 2) buzz(90); else if (kind == 3) buzz(18, 70, 18, 70, 18);
    }

    /* ---------- 追蹤 ---------- */
    volatile int ring;
    final float[] c = new float[3];
    float lastAz, speed; long lastT, lastCap; int quarter;
    final boolean[][] cov = {new boolean[36], new boolean[36]};
    static float norm(float a) { a %= 360; return a > 180 ? a - 360 : a <= -180 ? a + 360 : a; }
    int covered(int r) { int n = 0; for (boolean b : cov[r]) if (b) n++; return n * 10; }

    void track(Frame f) {
        if (closing) return;
        Camera cam = f.getCamera();
        if (cam.getTrackingState() != TrackingState.TRACKING) {
            TrackingFailureReason r = cam.getTrackingFailureReason();
            tell(r == TrackingFailureReason.INSUFFICIENT_LIGHT ? "太暗了，追蹤不到位置" : r == TrackingFailureReason.EXCESSIVE_MOTION ? "慢一點" : r == TrackingFailureReason.INSUFFICIENT_FEATURES ? "背景太單調，換有東西的地方" : "慢慢移動手機，建立追蹤", ring == 0 ? -1 : 3);
            return;
        }
        Pose p = cam.getDisplayOrientedPose();
        float[] t = p.getTranslation(), z = p.getZAxis(), x = p.getXAxis(), y = p.getYAxis();
        float roll = (float) Math.toDegrees(Math.atan2(x[1], y[1]));
        if (ring == 0) {
            float d = depth(f);
            hud.dist = d > 0 ? d : -1; hud.color = 0xfffbf3e4;
            tell(d > 0 && d < .7f ? "退後一點" : d > 1.9f ? "靠近一點" : "把頭放進圓圈，按開始", -1);
            if (wantStart) {
                wantStart = false;
                /* 量得到深度就用深度，量到的是臉的表面，再往後 9 公分是頭的中心；量不到就假設站在目標距離 */
                float r = d > .5f && d < 2.2f ? d + .09f : target;
                for (int k = 0; k < 3; k++) c[k] = t[k] - z[k] * r;
                ring = 1; quarter = 0; lastT = 0;
                speak("開始，慢慢往旁邊繞一圈"); buzz(20);
                runOnUiThread(new Runnable() { public void run() { go.setText("完成"); } });
            }
            return;
        }
        float dx = t[0] - c[0], dy = t[1] - c[1], dz = t[2] - c[2], dist = (float) Math.sqrt(dx * dx + dy * dy + dz * dz);
        float az = (float) Math.toDegrees(Math.atan2(dx, dz)), el = (float) Math.toDegrees(Math.asin(dy / Math.max(.01f, dist)));
        long now = System.nanoTime();
        if (lastT > 0) { float dt = (now - lastT) / 1e9f; if (dt > .02f) { speed += .25f * (Math.abs(norm(az - lastAz)) / dt - speed); lastAz = az; lastT = now; } } else { lastAz = az; lastT = now; speed = 0; }
        float aim = (float) Math.toDegrees(Math.acos(Math.max(-1, Math.min(1, (z[0] * dx + z[1] * dy + z[2] * dz) / dist))));
        int r = ring - 1;
        float off = dist - target;
        hud.dist = dist; hud.az = az; hud.ring = ring; hud.deg = covered(r); hud.cov = cov[r];
        hud.color = Math.abs(off) <= .10f ? 0xffa9d08a : Math.abs(off) <= .25f ? 0xfff0c25e : 0xffff9b6b;
        String m = null; int kind = 0;
        if (aim > 14) { m = "鏡頭對準頭部"; kind = 3; }
        else if (Math.abs(roll) > tol) { m = "手機歪了，轉正一點"; kind = 1; }
        else if (off > .10f) { m = "靠近一點"; kind = 2; }
        else if (off < -.10f) { m = "退後一點"; kind = 2; }
        else if (ring == 1 && el > 16) { m = "手機放低，和臉同高"; kind = 3; }
        else if (ring == 1 && el < -16) { m = "手機舉高，和臉同高"; kind = 3; }
        else if (ring == 2 && el < 26) { m = "手機再舉高，往下拍"; kind = 3; }
        else if (ring == 2 && el > 62) { m = "手機放低一點"; kind = 3; }
        else if (speed > 24) { m = "慢一點"; kind = 3; }
        if (m != null) { tell(m, kind); return; }
        tell(ring == 1 ? "很好，慢慢繞" : "很好，繼續拍頭頂", 0);
        long ms = System.currentTimeMillis();
        if (ms < quiet || ms - lastCap < 240 || busy.get() > 1 || shots.size() >= MAX) return;
        float step = ring == 1 ? 7.5f : 15f;
        synchronized (shots) { for (Shot s : shots) if (s.ring == ring && Math.abs(norm(s.az - az)) < step) return; }
        /* 頭部中心在相機座標的位置，用來裁切 */ float cx = -(dx * x[0] + dy * x[1] + dz * x[2]), cyy = -(dx * y[0] + dy * y[1] + dz * y[2]), cz = dx * z[0] + dy * z[1] + dz * z[2];
        grab(f, cam, az, el, dist, roll, cx / cz, cyy / cz);
    }

    float depth(Frame f) {
        Image im = null;
        try {
            im = f.acquireDepthImage16Bits();
            Image.Plane p = im.getPlanes()[0]; ByteBuffer b = p.getBuffer().order(ByteOrder.LITTLE_ENDIAN);
            int w = im.getWidth(), h = im.getHeight(); ArrayList<Integer> v = new ArrayList<Integer>();
            for (int j = h * 45 / 100; j < h * 55 / 100; j++) for (int i = w * 45 / 100; i < w * 55 / 100; i++) { int d = b.getShort(j * p.getRowStride() + i * p.getPixelStride()) & 0xffff; if (d > 0) v.add(d); }
            if (v.size() < 10) return -1;
            Collections.sort(v);
            return v.get(v.size() / 2) / 1000f;
        } catch (Throwable t) { return -1; } finally { if (im != null) im.close(); }
    }

    void grab(Frame f, Camera cam, float az, float el, float dist, float roll, final float px, final float py) {
        final Image im;
        try { im = f.acquireCameraImage(); } catch (Throwable t) { return; }
        final int w = im.getWidth(), h = im.getHeight(); final byte[] nv;
        try { nv = nv21(im); } finally { im.close(); }
        final Shot s = new Shot(); s.az = az; s.el = el; s.d = dist; s.roll = roll; s.ring = ring; final float fpx = cam.getImageIntrinsics().getFocalLength()[0];
        s.file = String.format(Locale.US, "s%03d.jpg", (int) (System.nanoTime() / 1000000 % 1000000));
        lastCap = System.currentTimeMillis(); shots.add(s); busy.incrementAndGet();
        work.execute(new Runnable() { public void run() {
            try {
                s.sharp = sharp(nv, w, h);
                if (blurry(s)) { shots.remove(s); return; }   /* 模糊的不要，經過同一個角度會再拍 */
                ByteArrayOutputStream o = new ByteArrayOutputStream(); new YuvImage(nv, ImageFormat.NV21, w, h, null).compressToJpeg(new Rect(0, 0, w, h), 92, o);
                BitmapFactory.Options op = new BitmapFactory.Options(); op.inPreferredConfig = Bitmap.Config.ARGB_8888;
                Bitmap b = BitmapFactory.decodeByteArray(o.toByteArray(), 0, o.size(), op); Matrix m = new Matrix(); m.postRotate(sensorDeg);
                Bitmap u0 = Bitmap.createBitmap(b, 0, 0, w, h, m, true);
                /* 只留頭部附近 60 公分高的範圍：在 1.2 公尺外，頭只佔畫面一小塊 */
                int uw = u0.getWidth(), uh = u0.getHeight(), ch = Math.min(uh, Math.round(fpx * .60f / s.d)), cw = Math.min(uw, Math.round(ch * .75f)), ox = Math.max(0, Math.min(uw - cw, Math.round(uw / 2f + fpx * px - cw / 2f))), oy = Math.max(0, Math.min(uh - ch, Math.round(uh / 2f - fpx * py - ch / 2f)));
                Bitmap u = Bitmap.createBitmap(u0, ox, oy, cw, ch); s.fh = fpx / ch; s.cx = (uw / 2f - ox) / cw; s.cy = (uh / 2f - oy) / ch; s.w = u.getWidth(); s.h = u.getHeight();
                FileOutputStream os = new FileOutputStream(new File(dir(ScanActivity.this), s.file)); u.compress(Bitmap.CompressFormat.JPEG, 90, os); os.close(); if (u0 != b) b.recycle(); if (u != u0) u0.recycle(); u.recycle();
                mark(s);
            } catch (Throwable t) { shots.remove(s); } finally { busy.decrementAndGet(); }
        } });
    }
    boolean blurry(Shot s) { ArrayList<Double> v = new ArrayList<Double>(); synchronized (shots) { for (Shot q : shots) if (q != s && q.sharp > 0) v.add(q.sharp); } if (v.size() < 4) return false; Collections.sort(v); return s.sharp < v.get(v.size() / 2) * .4; }

    /** 記下完成的角度：每 90 度輕震，整圈完成換下一圈 */
    void mark(Shot s) {
        int r = s.ring - 1; float half = s.ring == 1 ? 6 : 11;
        for (int i = 0; i < 36; i++) if (Math.abs(norm(i * 10 - s.az)) <= half) cov[r][i] = true;
        int g = covered(r);
        if (ring != s.ring) return;
        if (g >= (r == 0 ? 340 : 330)) {
            buzz(20, 60, 40, 60, 60);
            if (r == 0) { ring = 2; quarter = 0; lastSay = System.currentTimeMillis(); speak("第一圈完成。手機舉高，往下拍頭頂，再繞一圈"); }
            else { speak("掃描完成"); runOnUiThread(new Runnable() { public void run() { finishScan(); } }); }
        } else if (g / 90 > quarter) { quarter = g / 90; buzz(14); }
        hud.postInvalidate();
    }

    static byte[] nv21(Image im) {
        int w = im.getWidth(), h = im.getHeight(); byte[] o = new byte[w * h * 3 / 2]; Image.Plane[] p = im.getPlanes();
        ByteBuffer y = p[0].getBuffer(); int rs = p[0].getRowStride();
        for (int j = 0; j < h; j++) { y.position(j * rs); y.get(o, j * w, w); }
        ByteBuffer u = p[1].getBuffer(), v = p[2].getBuffer(); int ur = p[1].getRowStride(), up = p[1].getPixelStride(), vr = p[2].getRowStride(), vp = p[2].getPixelStride(), k = w * h;
        for (int j = 0; j < h / 2; j++) for (int i = 0; i < w / 2; i++) { o[k++] = v.get(j * vr + i * vp); o[k++] = u.get(j * ur + i * up); }
        return o;
    }
    /** 中央區域的清晰度（拉普拉斯變異數） */
    static double sharp(byte[] y, int w, int h) {
        double s = 0, q = 0; int n = 0;
        for (int j = h / 4; j < h * 3 / 4; j += 2) for (int i = w / 4; i < w * 3 / 4; i += 2) { int k = j * w + i; double l = 4 * (y[k] & 255) - (y[k - 1] & 255) - (y[k + 1] & 255) - (y[k - w] & 255) - (y[k + w] & 255); s += l; q += l * l; n++; }
        s /= n; return q / n - s * s;
    }

    /* ---------- 相機畫面 ---------- */
    int tex, prog, vw, vh; FloatBuffer pos = fb(new float[]{-1, -1, 1, -1, -1, 1, 1, 1}), uv = fb(new float[8]);
    static FloatBuffer fb(float[] a) { FloatBuffer b = ByteBuffer.allocateDirect(a.length * 4).order(ByteOrder.nativeOrder()).asFloatBuffer(); b.put(a).position(0); return b; }
    static int sh(int t, String s) { int k = GLES20.glCreateShader(t); GLES20.glShaderSource(k, s); GLES20.glCompileShader(k); return k; }
    @Override public void onSurfaceCreated(GL10 g, EGLConfig e) {
        int[] t = new int[1]; GLES20.glGenTextures(1, t, 0); tex = t[0]; int T = GLES11Ext.GL_TEXTURE_EXTERNAL_OES; GLES20.glBindTexture(T, tex);
        GLES20.glTexParameteri(T, GLES20.GL_TEXTURE_MIN_FILTER, GLES20.GL_LINEAR); GLES20.glTexParameteri(T, GLES20.GL_TEXTURE_MAG_FILTER, GLES20.GL_LINEAR); GLES20.glTexParameteri(T, GLES20.GL_TEXTURE_WRAP_S, GLES20.GL_CLAMP_TO_EDGE); GLES20.glTexParameteri(T, GLES20.GL_TEXTURE_WRAP_T, GLES20.GL_CLAMP_TO_EDGE);
        prog = GLES20.glCreateProgram();
        GLES20.glAttachShader(prog, sh(GLES20.GL_VERTEX_SHADER, "attribute vec4 p;attribute vec2 q;varying vec2 v;void main(){gl_Position=p;v=q;}"));
        GLES20.glAttachShader(prog, sh(GLES20.GL_FRAGMENT_SHADER, "#extension GL_OES_EGL_image_external : require\nprecision mediump float;varying vec2 v;uniform samplerExternalOES s;void main(){gl_FragColor=texture2D(s,v);}"));
        GLES20.glLinkProgram(prog); glReady = true;
    }
    @Override public void onSurfaceChanged(GL10 g, int w, int h) { vw = w; vh = h; GLES20.glViewport(0, 0, w, h); }
    @SuppressWarnings("deprecation") @Override public void onDrawFrame(GL10 g) {
        GLES20.glClearColor(0, 0, 0, 1); GLES20.glClear(GLES20.GL_COLOR_BUFFER_BIT);
        Session s = session; if (s == null || !glReady) return;
        try {
            s.setCameraTextureName(tex); s.setDisplayGeometry(getWindowManager().getDefaultDisplay().getRotation(), vw, vh);
            Frame f = s.update(); if (f.getTimestamp() == 0) return;
            f.transformCoordinates2d(Coordinates2d.OPENGL_NORMALIZED_DEVICE_COORDINATES, pos, Coordinates2d.TEXTURE_NORMALIZED, uv); pos.position(0); uv.position(0);
            GLES20.glUseProgram(prog); GLES20.glActiveTexture(GLES20.GL_TEXTURE0); GLES20.glBindTexture(GLES11Ext.GL_TEXTURE_EXTERNAL_OES, tex);
            int a = GLES20.glGetAttribLocation(prog, "p"), b = GLES20.glGetAttribLocation(prog, "q");
            GLES20.glVertexAttribPointer(a, 2, GLES20.GL_FLOAT, false, 0, pos); GLES20.glVertexAttribPointer(b, 2, GLES20.GL_FLOAT, false, 0, uv); GLES20.glEnableVertexAttribArray(a); GLES20.glEnableVertexAttribArray(b); GLES20.glDrawArrays(GLES20.GL_TRIANGLE_STRIP, 0, 4);
            track(f); hud.postInvalidate();
        } catch (Throwable t) { /* 切到背景的瞬間會讀不到影格，下一張再試 */ }
    }

    /** 疊在相機上的提示：外圈是已完成的角度，顏色是距離 */
    final class Hud extends View {
        volatile String msg = "準備相機中"; volatile boolean ok; volatile float dist = -1, az; volatile int color = 0xfffbf3e4, deg, ring; volatile boolean[] cov; int top;
        final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
        Hud(Context c) { super(c); }
        void text(Canvas g, String s, float y, float size, int col, boolean bold) { p.setStyle(Paint.Style.FILL); p.setTextAlign(Paint.Align.CENTER); p.setTypeface(bold ? Typeface.DEFAULT_BOLD : Typeface.DEFAULT); p.setTextSize(dp(size)); p.setColor(col); g.drawText(s, getWidth() / 2f, y, p); }
        @Override protected void onDraw(Canvas g) {
            float w = getWidth(), h = getHeight(), cy = h * .46f, r = Math.min(w * .42f, h * .28f);
            p.setStyle(Paint.Style.FILL); p.setColor(0x9e14100c); g.drawRect(0, 0, w, top + dp(64), p);
            text(g, ring == 0 ? "環繞掃描" : "第 " + ring + " 圈，共 2 圈", top + dp(28), 17, 0xfffbf3e4, true);
            text(g, ring == 0 ? "受測者坐正，閉嘴，不要動" : ring == 1 ? "手機和臉同高，慢慢繞" : "手機舉高，往下拍頭頂", top + dp(50), 13, 0xffdccdb4, false);
            p.setTextSize(dp(18)); p.setTypeface(Typeface.DEFAULT_BOLD); float tw = p.measureText(msg) / 2 + dp(18), my = top + dp(100);
            p.setColor(ok ? 0xf24c6b34 : 0xd914100c); g.drawRoundRect(new RectF(w / 2 - tw, my - dp(24), w / 2 + tw, my + dp(24)), dp(10), dp(10), p); text(g, msg, my + dp(6.5f), 18, 0xfffbf3e4, true);
            p.setStyle(Paint.Style.STROKE); p.setStrokeCap(Paint.Cap.BUTT); p.setStrokeWidth(dp(4)); p.setColor(color); g.drawCircle(w / 2, cy, r, p);
            boolean[] v = cov; if (v == null) return;
            /* 目前的位置固定在正下方，完成的角度跟著轉 */ RectF o = new RectF(w / 2 - r - dp(12), cy - r - dp(12), w / 2 + r + dp(12), cy + r + dp(12)); p.setStrokeWidth(dp(9));
            for (int i = 0; i < 36; i++) { p.setColor(v[i] ? 0xffa9d08a : 0x59fbf3e4); g.drawArc(o, 90 - (i * 10 - az) - 4, 8, false, p); }
            p.setStyle(Paint.Style.FILL); p.setColor(0xfffbf3e4); g.drawCircle(w / 2, cy + r + dp(12), dp(7), p);
            text(g, dist > 0 ? String.format(Locale.TAIWAN, "%.2f 公尺", dist) : "", cy + r + dp(54), 22, color, true); text(g, "已繞 " + deg + "°", cy + r + dp(80), 15, 0xfffbf3e4, true);
        }
    }
}
