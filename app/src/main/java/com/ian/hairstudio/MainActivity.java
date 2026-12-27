package com.ian.hairstudio;

import android.app.Activity;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.ComponentName;
import android.content.ContentValues;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ActivityInfo;
import android.content.pm.PackageManager;
import android.Manifest;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.provider.MediaStore;
import android.provider.Settings;
import android.util.Base64;
import android.view.Display;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowInsets;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.PermissionRequest;
import android.webkit.WebChromeClient;
import android.webkit.ValueCallback;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;

import org.json.JSONObject;

import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.util.ArrayList;
import java.util.HashMap;

/**
 * 髮型試衣間：assets/index.html 以 https://app.local/ 載入 WebView，原生端用 NB 提供震動、更新、分享、圖示、方向。
 * 沿用棋樂無窮的外殼架構重新整理；棋類引擎、好友通知都沒有帶過來；相機、水平感測是新寫的。
 */
public class MainActivity extends Activity {
    static final String HOST = "app.local";
    static final int ICONS = 7;
    static final int PAPER = Color.parseColor("#efe5d3");
    static MainActivity cur;

    WebView web;
    FrameLayout root;
    static final int REQ_FILE = 11, REQ_CAM = 12, REQ_SCAN = 13;
    ValueCallback<Uri[]> fileCb;
    PermissionRequest camReq;
    android.speech.tts.TextToSpeech tts;
    boolean ttsOk;
    /** 水平儀：加速度感測器，只在拍攝畫面打開時啟動，每秒約 15 次 */
    final android.hardware.SensorEventListener tilt = new android.hardware.SensorEventListener() {
        long last;
        float x, y, z;
        boolean has;
        @Override public void onSensorChanged(android.hardware.SensorEvent e) {
            float k = has ? .25f : 1f; has = true;   /* 平滑，避免手震造成亂跳 */
            x += k * (e.values[0] - x); y += k * (e.values[1] - y); z += k * (e.values[2] - z);
            long now = System.currentTimeMillis();
            if (now - last < 66) return;
            last = now;
            js(String.format(java.util.Locale.US, "window.Tilt&&Tilt.on(%.3f,%.3f,%.3f)", x, y, z));
        }
        @Override public void onAccuracyChanged(android.hardware.Sensor s, int a) { }
    };
    boolean tiltOn;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        cur = this;
        getWindow().setStatusBarColor(PAPER);
        getWindow().setNavigationBarColor(PAPER);
        barsLight(true);
        web = new WebView(this);
        web.setLayoutParams(new ViewGroup.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        web.setBackgroundColor(PAPER);
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setHapticFeedbackEnabled(false);
        root = new FrameLayout(this);
        root.setBackgroundColor(PAPER);
        root.addView(web);
        setContentView(root);
        /* Android 15 以上一律滿版到邊：自己留出狀態列、導覽列、鍵盤的位置 */
        if (Build.VERSION.SDK_INT >= 35) root.setOnApplyWindowInsetsListener(new View.OnApplyWindowInsetsListener() {
            @Override public WindowInsets onApplyWindowInsets(View v, WindowInsets ins) {
                android.graphics.Insets bars = ins.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                android.graphics.Insets ime = ins.getInsets(WindowInsets.Type.ime());
                v.setPadding(bars.left, bars.top, bars.right, Math.max(bars.bottom, ime.bottom));
                return WindowInsets.CONSUMED;
            }
        });
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(true);   /* 讀取使用者自己選的照片 */
        s.setSupportZoom(false);
        s.setTextZoom(100);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        web.addJavascriptInterface(new Bridge(), "NB");
        web.setWebViewClient(new Client());
        web.setWebChromeClient(new Chrome());
        web.loadUrl("https://" + HOST + "/index.html");
        if (b == null) intake(getIntent());
    }

    @Override protected void onNewIntent(Intent i) { super.onNewIntent(i); setIntent(i); intake(i); }

    /* ---- 接收其他 App 分享來的圖片：先存成暫存檔，再由網頁端預覽、確認後才存進髮型書 ---- */
    static final int IN_MAX = 12; static final long IN_BYTES = 40L << 20;
    static File inDir(Context c) { File d = new File(c.getCacheDir(), "in"); d.mkdirs(); return d; }
    final org.json.JSONArray inbox = new org.json.JSONArray();
    void intake(Intent i) {
        if (i == null || i.getType() == null || !i.getType().startsWith("image/")) return;
        final ArrayList<Uri> L = new ArrayList<Uri>();
        try {
            if (Intent.ACTION_SEND.equals(i.getAction())) { Uri u = i.getParcelableExtra(Intent.EXTRA_STREAM); if (u != null) L.add(u); }
            else if (Intent.ACTION_SEND_MULTIPLE.equals(i.getAction())) { ArrayList<Uri> a = i.getParcelableArrayListExtra(Intent.EXTRA_STREAM); if (a != null) L.addAll(a); }
        } catch (Throwable t) { return; }
        if (L.isEmpty()) return;
        new Thread() { @Override public void run() {
            int bad = 0; long stamp = System.currentTimeMillis();
            for (int k = 0; k < L.size() && k < IN_MAX; k++) {
                Uri u = L.get(k); File f = new File(inDir(MainActivity.this), "i" + stamp + k + ".img"); InputStream in = null; OutputStream out = null;
                try {
                    if (!"content".equals(u.getScheme())) throw new Exception("scheme");   /* 只收系統授權的分享，不讀檔案路徑 */
                    in = getContentResolver().openInputStream(u); out = new FileOutputStream(f); byte[] b = new byte[65536]; int n; long t = 0;
                    while ((n = in.read(b)) > 0) { t += n; if (t > IN_BYTES) throw new Exception("too big"); out.write(b, 0, n); }
                    out.close(); out = null; synchronized (inbox) { inbox.put(f.getName()); }
                } catch (Throwable e) { bad++; f.delete(); }
                finally { try { if (in != null) in.close(); if (out != null) out.close(); } catch (Exception e) { } }
            }
            final int no = bad + Math.max(0, L.size() - IN_MAX);
            runOnUiThread(new Runnable() { public void run() { if (web != null) web.evaluateJavascript("window.__shared&&__shared(" + no + ")", null); } });
        } }.start();
    }

    @Override protected void onResume() { super.onResume(); if (web != null) web.onResume(); fastDisplay(); if (tiltOn) sensor(true); }
    @Override protected void onPause() { super.onPause(); sensor(false); if (tts != null) tts.stop(); if (web != null) web.onPause(); }
    @Override protected void onDestroy() { if (cur == this) cur = null; if (tts != null) tts.shutdown(); super.onDestroy(); }

    void js(final String code) { runOnUiThread(new Runnable() { public void run() { try { if (web != null) web.evaluateJavascript(code, null); } catch (Throwable t) { } } }); }
    void sensor(boolean on) {
        android.hardware.SensorManager sm = (android.hardware.SensorManager) getSystemService(Context.SENSOR_SERVICE);
        sm.unregisterListener(tilt);
        android.hardware.Sensor a = sm.getDefaultSensor(android.hardware.Sensor.TYPE_ACCELEROMETER);
        if (on && a != null) sm.registerListener(tilt, a, android.hardware.SensorManager.SENSOR_DELAY_UI);
    }

    /** 相機只給 App 自己的頁面，而且只給影像，不給麥克風 */
    void camera(PermissionRequest r) {
        boolean video = false;
        for (String x : r.getResources()) if (PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(x)) video = true;
        if (!video || r.getOrigin() == null || !HOST.equals(r.getOrigin().getHost())) { r.deny(); return; }
        if (checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) { r.grant(new String[]{PermissionRequest.RESOURCE_VIDEO_CAPTURE}); return; }
        if (camReq != null) camReq.deny();
        camReq = r;
        requestPermissions(new String[]{Manifest.permission.CAMERA}, REQ_CAM);
    }
    @Override public void onRequestPermissionsResult(int q, String[] p, int[] g) {
        super.onRequestPermissionsResult(q, p, g);
        if (q != REQ_CAM || camReq == null) return;
        PermissionRequest r = camReq; camReq = null;
        if (g.length > 0 && g[0] == PackageManager.PERMISSION_GRANTED) r.grant(new String[]{PermissionRequest.RESOURCE_VIDEO_CAPTURE}); else r.deny();
    }
    @Override protected void onActivityResult(int req, int res, Intent d) {
        super.onActivityResult(req, res, d);
        if (req == REQ_SCAN) {
            String list = res == RESULT_OK && d != null ? d.getStringExtra("list") : null, why = d == null ? "CANCEL" : d.getStringExtra("why");
            js("window.Scan&&Scan.done(" + (list == null ? "null" : list) + "," + JSONObject.quote(why == null ? "" : why) + ")");
            return;
        }
        if (req != REQ_FILE || fileCb == null) return;
        ValueCallback<Uri[]> cb = fileCb; fileCb = null;
        ArrayList<Uri> out = new ArrayList<Uri>();
        if (res == RESULT_OK && d != null) {
            if (d.getClipData() != null) for (int i = 0; i < d.getClipData().getItemCount(); i++) out.add(d.getClipData().getItemAt(i).getUri());
            else if (d.getData() != null) out.add(d.getData());
        }
        cb.onReceiveValue(out.isEmpty() ? null : out.toArray(new Uri[0]));
        if (out.isEmpty()) js("window.__noFile&&__noFile()");
    }
    class Chrome extends WebChromeClient {
        @Override public void onPermissionRequest(final PermissionRequest r) { runOnUiThread(new Runnable() { public void run() { try { camera(r); } catch (Throwable t) { r.deny(); } } }); }
        @Override public void onPermissionRequestCanceled(PermissionRequest r) { if (camReq == r) camReq = null; }
        @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
            if (fileCb != null) fileCb.onReceiveValue(null);
            fileCb = cb;
            Intent i = new Intent(Intent.ACTION_GET_CONTENT).addCategory(Intent.CATEGORY_OPENABLE).setType("image/*");
            if (p.getMode() == FileChooserParams.MODE_OPEN_MULTIPLE) i.putExtra(Intent.EXTRA_ALLOW_MULTIPLE, true);
            try { startActivityForResult(Intent.createChooser(i, "選擇照片"), REQ_FILE); } catch (Exception e) { fileCb = null; cb.onReceiveValue(null); }
            return true;
        }
    }

    @Override public void onBackPressed() {
        web.evaluateJavascript("(window.__back&&window.__back())?1:0", new ValueCallback<String>() {
            @Override public void onReceiveValue(String v) { if (!"1".equals(v)) moveTaskToBack(true); }
        });
    }

    /** 螢幕支援 90／120Hz 就要求最高更新率；省電模式時系統仍可能限制 */
    @SuppressWarnings("deprecation") void fastDisplay() {
        try {
            Display.Mode now = getWindowManager().getDefaultDisplay().getMode(), best = now;
            for (Display.Mode m : getWindowManager().getDefaultDisplay().getSupportedModes())
                if (m.getPhysicalWidth() == now.getPhysicalWidth() && m.getPhysicalHeight() == now.getPhysicalHeight() && m.getRefreshRate() > best.getRefreshRate() + .5f) best = m;
            WindowManager.LayoutParams p = getWindow().getAttributes();
            if (p.preferredDisplayModeId != best.getModeId()) { p.preferredDisplayModeId = best.getModeId(); getWindow().setAttributes(p); }
            if (Build.VERSION.SDK_INT >= 35)   /* 用反射呼叫，較舊的 SDK 也能編譯 */
                View.class.getMethod("setRequestedFrameRate", float.class).invoke(web, View.class.getField("REQUESTED_FRAME_RATE_CATEGORY_HIGH").getFloat(null));
        } catch (Throwable t) { /* 不支援就用系統預設 */ }
    }

    @SuppressWarnings("deprecation") void barsLight(boolean light) {
        getWindow().getDecorView().setSystemUiVisibility(light ? View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR | View.SYSTEM_UI_FLAG_LIGHT_NAVIGATION_BAR : 0);
    }

    /** 原生 → 網頁：更新進度 */
    static void emit(String type, final String json) {
        final MainActivity a = cur;
        if (a == null || a.web == null || !"apk".equals(type)) return;
        final String js = "window.Upd&&Upd.onApk(" + JSONObject.quote(json) + ")";
        a.runOnUiThread(new Runnable() { public void run() { try { a.web.evaluateJavascript(js, null); } catch (Throwable t) { } } });
    }

    static String mime(String p) {
        p = p.toLowerCase();
        if (p.endsWith(".html")) return "text/html";
        if (p.endsWith(".js")) return "application/javascript";
        if (p.endsWith(".css")) return "text/css";
        if (p.endsWith(".json") || p.endsWith(".webmanifest")) return "application/json";
        if (p.endsWith(".png")) return "image/png";
        if (p.endsWith(".jpg")) return "image/jpeg";
        if (p.endsWith(".webp")) return "image/webp";
        if (p.endsWith(".wasm")) return "application/wasm";
        return "application/octet-stream";
    }

    void openExternal(String url) {
        try {
            Uri u = Uri.parse(url);
            if (!"https".equals(u.getScheme())) return;
            startActivity(new Intent(Intent.ACTION_VIEW, u).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        } catch (Exception e) { Toast.makeText(this, "無法開啟連結", Toast.LENGTH_SHORT).show(); }
    }

    class Client extends WebViewClient {
        @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
            Uri u = r.getUrl();
            if (!HOST.equals(u.getHost())) return null;
            String p = u.getPath();
            if (p == null || p.isEmpty() || p.equals("/")) p = "/index.html";
            try {
                InputStream in = p.matches("/in/i\\d+\\.img") ? new java.io.FileInputStream(new File(inDir(MainActivity.this), p.substring(4))) : p.matches("/scan/s\\d+\\.jpg") ? new java.io.FileInputStream(new File(ScanActivity.dir(MainActivity.this), p.substring(6))) : getAssets().open(p.substring(1));
                String m = mime(p);
                WebResourceResponse res = new WebResourceResponse(m, m.startsWith("text/") || m.endsWith("javascript") || m.endsWith("json") ? "utf-8" : null, in);
                HashMap<String, String> h = new HashMap<String, String>();
                h.put("Access-Control-Allow-Origin", "https://" + HOST);
                res.setResponseHeaders(h);
                return res;
            } catch (Exception e) { return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", null, new ByteArrayInputStream(new byte[0])); }
        }
        /* App 內只顯示自己的頁面，其他網址一律交給瀏覽器 */
        @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
            if (HOST.equals(r.getUrl().getHost())) return false;
            openExternal(r.getUrl().toString());
            return true;
        }
    }

    /** 網頁呼叫的介面。方法名稱與棋樂無窮相同的，行為也相同 */
    class Bridge {
        @JavascriptInterface public String version() { try { return getPackageManager().getPackageInfo(getPackageName(), 0).versionName; } catch (Exception e) { return ""; } }

        /* ---- 震動 ---- */
        @JavascriptInterface public void vibrate(int ms) { vibrate2(ms, 0); }
        @JavascriptInterface public void vibrate2(int ms, int amp) {
            try {
                Vibrator v = (Vibrator) getSystemService(Context.VIBRATOR_SERVICE);
                if (v == null) return;
                ms = Math.max(1, Math.min(600, ms));
                boolean ctl = amp > 0 && v.hasAmplitudeControl();
                v.vibrate(VibrationEffect.createOneShot(ms, ctl ? Math.min(255, amp) : VibrationEffect.DEFAULT_AMPLITUDE));
            } catch (Exception e) { }
        }

        /* ---- 拍攝：水平感測、語音提示、螢幕保持開著 ---- */
        @JavascriptInterface public void tilt(final boolean on) { ui(new Runnable() { public void run() { tiltOn = on; sensor(on); } }); }
        /* 主鏡頭與前鏡頭的焦距 ÷ 感光元件長邊，近拍的透視校正用。不需要相機權限 */
        @JavascriptInterface public String camInfo() {
            /* front／back：焦距除以感光元件長邊；list：每顆鏡頭；main：等效焦段最接近 24 毫米的後鏡頭 */
            org.json.JSONObject o = new org.json.JSONObject(); org.json.JSONArray list = new org.json.JSONArray(); double best = 99;
            try {
                android.hardware.camera2.CameraManager m = (android.hardware.camera2.CameraManager) getSystemService(CAMERA_SERVICE);
                for (String id : m.getCameraIdList()) {
                    android.hardware.camera2.CameraCharacteristics c = m.getCameraCharacteristics(id);
                    Integer f = c.get(android.hardware.camera2.CameraCharacteristics.LENS_FACING);
                    float[] a = c.get(android.hardware.camera2.CameraCharacteristics.LENS_INFO_AVAILABLE_FOCAL_LENGTHS);
                    android.util.SizeF s = c.get(android.hardware.camera2.CameraCharacteristics.SENSOR_INFO_PHYSICAL_SIZE);
                    if (f == null || a == null || a.length == 0 || s == null || s.getWidth() <= 0) continue;
                    String k = f == 0 ? "front" : f == 1 ? "back" : null; if (k == null) continue;
                    double v = a[0] / Math.max(s.getWidth(), s.getHeight()), eq = a[0] * 43.27 / Math.hypot(s.getWidth(), s.getHeight()), d = Math.abs(eq - 24);
                    list.put(new org.json.JSONObject().put("id", id).put("k", k).put("eq", Math.round(eq * 10) / 10.0).put("v", v));
                    if (f == 1 && d < best - 1.5) { best = d; o.put("main", id); if (v > .4 && v < 1.4) o.put("back", v); }
                    if (f == 0 && !o.has("front") && v > .4 && v < 1.4) o.put("front", v);
                }
                o.put("list", list);
            } catch (Exception e) { }
            return o.toString();
        }
        @JavascriptInterface public void keepOn(final int on) { ui(new Runnable() { public void run() { if (on == 1) getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); else getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON); } }); }
        @JavascriptInterface public void hush() { ui(new Runnable() { public void run() { if (tts != null) tts.stop(); } }); }
        @JavascriptInterface public void say(final String text, final float pitch, final float rate, final float vol) {
            ui(new Runnable() { public void run() {
                if (tts == null) {
                    tts = new android.speech.tts.TextToSpeech(MainActivity.this, new android.speech.tts.TextToSpeech.OnInitListener() { public void onInit(int st) {
                        if (st != 0) return;
                        int r = tts.setLanguage(java.util.Locale.TAIWAN); if (r < 0) r = tts.setLanguage(java.util.Locale.CHINESE);
                        ttsOk = r >= 0; if (ttsOk) say(text, pitch, rate, vol);
                    } });
                    return;
                }
                if (!ttsOk) return;
                tts.setPitch(pitch); tts.setSpeechRate(rate);
                Bundle b = new Bundle(); b.putFloat(android.speech.tts.TextToSpeech.Engine.KEY_PARAM_VOLUME, vol);
                tts.speak(text, android.speech.tts.TextToSpeech.QUEUE_FLUSH, b, "v");
            } });
        }

        /* ---- 環繞掃描（ARCore） ---- */
        /** ok 可用、install 需要安裝 Google Play 服務 AR 版、wait 還在確認、no 不支援 */
        @JavascriptInterface public String arState() {
            try {
                com.google.ar.core.ArCoreApk.Availability a = com.google.ar.core.ArCoreApk.getInstance().checkAvailability(MainActivity.this);
                return a.isTransient() ? "wait" : a == com.google.ar.core.ArCoreApk.Availability.SUPPORTED_INSTALLED ? "ok" : a.isSupported() ? "install" : "no";
            } catch (Throwable t) { return "no"; }
        }
        @JavascriptInterface public void arScan(final String opt) { ui(new Runnable() { public void run() {
            Intent i = new Intent(MainActivity.this, ScanActivity.class);
            try { JSONObject o = new JSONObject(opt); i.putExtra("dist", (float) o.optDouble("dist", 1.2)).putExtra("tol", (float) o.optDouble("tol", 3)).putExtra("say", o.optBoolean("say", true)).putExtra("vib", o.optBoolean("vib", true)).putExtra("amp", o.optInt("amp", 150)); } catch (Exception e) { }
            startActivityForResult(i, REQ_SCAN);
        } }); }
        @JavascriptInterface public void scanClear() { ScanActivity.clear(MainActivity.this); }

        /* ---- 更新 ---- */
        @JavascriptInterface public boolean canInstall() { return getPackageManager().canRequestPackageInstalls(); }
        @JavascriptInterface public void askInstall() { ui(new Runnable() { public void run() { startActivity(new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:" + getPackageName()))); } }); }
        @JavascriptInterface public void installApk(String url) { Updater.start(MainActivity.this, url); }

        /* ---- 外觀 ---- */
        @JavascriptInterface public void setBars(final String color, final boolean light) {
            ui(new Runnable() { public void run() {
                int c = Color.parseColor(color);
                getWindow().setStatusBarColor(c); getWindow().setNavigationBarColor(c);
                web.setBackgroundColor(c); root.setBackgroundColor(c); barsLight(light);
            } });
        }
        /** 0 跟著手機旋轉、1 固定橫式、2 固定直式 */
        @JavascriptInterface public void orient(final int m) {
            ui(new Runnable() { public void run() {
                setRequestedOrientation(m == 1 ? ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE : m == 2 ? ActivityInfo.SCREEN_ORIENTATION_PORTRAIT : ActivityInfo.SCREEN_ORIENTATION_FULL_USER);
            } });
        }
        /** 換桌面圖示：7 個 activity-alias 只開一個 */
        @JavascriptInterface public boolean setLook(int icon) {
            if (icon < 0 || icon >= ICONS) return false;
            try {
                PackageManager pm = getPackageManager();
                String pk = getPackageName();
                pm.setComponentEnabledSetting(new ComponentName(pk, "com.ian.hairstudio.L" + icon), PackageManager.COMPONENT_ENABLED_STATE_ENABLED, PackageManager.DONT_KILL_APP);
                for (int i = 0; i < ICONS; i++) if (i != icon) pm.setComponentEnabledSetting(new ComponentName(pk, "com.ian.hairstudio.L" + i), PackageManager.COMPONENT_ENABLED_STATE_DISABLED, PackageManager.DONT_KILL_APP);
                return true;
            } catch (Throwable t) { return false; }
        }
        /** 螢幕目前與最高的更新率，流暢度測試用 */
        @SuppressWarnings("deprecation") @JavascriptInterface public String display() {
            JSONObject o = new JSONObject();
            try {
                Display d = getWindowManager().getDefaultDisplay();
                float max = 0; for (Display.Mode m : d.getSupportedModes()) max = Math.max(max, m.getRefreshRate());
                o.put("now", d.getRefreshRate()); o.put("max", max); o.put("model", Build.MODEL); o.put("sdk", Build.VERSION.SDK_INT);
                o.put("save", ((android.os.PowerManager) getSystemService(Context.POWER_SERVICE)).isPowerSaveMode());
            } catch (Throwable t) { }
            return o.toString();
        }

        /* ---- 分享、剪貼簿 ---- */
        @JavascriptInterface public void openUrl(final String url) { ui(new Runnable() { public void run() { openExternal(url); } }); }
        @JavascriptInterface public void copy(final String t) { ui(new Runnable() { public void run() { ((ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE)).setPrimaryClip(ClipData.newPlainText("text", t)); } }); }
        @JavascriptInterface public void share(final String text) { ui(new Runnable() { public void run() { startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, text), "分享")); } }); }
        @JavascriptInterface public String paste() { try { ClipData c = ((ClipboardManager) getSystemService(Context.CLIPBOARD_SERVICE)).getPrimaryClip(); return c == null || c.getItemCount() == 0 ? "" : String.valueOf(c.getItemAt(0).coerceToText(MainActivity.this)); } catch (Throwable t) { return ""; } }
        /** 分享進來、還沒處理的圖片檔名。讀過就清空清單，檔案等網頁端存好才刪 */
        @JavascriptInterface public String takeShared() { synchronized (inbox) { String s = inbox.toString(); while (inbox.length() > 0) inbox.remove(0); return s; } }
        @JavascriptInterface public void clearShared() { File[] L = inDir(MainActivity.this).listFiles(); if (L != null) for (File f : L) f.delete(); }
        /** 把文字和圖片交給指定的 App；沒安裝就開分享清單。不會自動送出。list＝[{mime,b64}] */
        @JavascriptInterface public String shareFiles(String list, final String text, final String pkg) {
            try {
                org.json.JSONArray a = new org.json.JSONArray(list); final ArrayList<Uri> us = new ArrayList<Uri>(); String mime = "image/*"; File d = ShareFiles.dir(MainActivity.this);
                for (int i = 0; i < a.length(); i++) { org.json.JSONObject o = a.getJSONObject(i); mime = o.optString("mime", "image/jpeg"); if (!mime.matches("image/(jpeg|png|webp)")) return "fail"; File f = new File(d, "s" + System.currentTimeMillis() + i + "." + mime.substring(6).replace("jpeg", "jpg")); OutputStream s = new FileOutputStream(f); s.write(Base64.decode(o.getString("b64"), Base64.DEFAULT)); s.close(); us.add(ShareFiles.uri(MainActivity.this, f)); }
                final Intent i = new Intent(us.size() > 1 ? Intent.ACTION_SEND_MULTIPLE : Intent.ACTION_SEND).setType(us.isEmpty() ? "text/plain" : us.size() > 1 ? "image/*" : mime).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                if (text != null && !text.isEmpty()) i.putExtra(Intent.EXTRA_TEXT, text);
                if (us.size() == 1) i.putExtra(Intent.EXTRA_STREAM, us.get(0)); else if (us.size() > 1) i.putParcelableArrayListExtra(Intent.EXTRA_STREAM, us);
                if (!us.isEmpty()) { ClipData c = ClipData.newRawUri("image", us.get(0)); for (int k = 1; k < us.size(); k++) c.addItem(new ClipData.Item(us.get(k))); i.setClipData(c); }
                final boolean to = pkg != null && pkg.matches("[a-zA-Z0-9_.]+") && getPackageManager().queryIntentActivities(new Intent(i).setPackage(pkg), 0).size() > 0;
                ui(new Runnable() { public void run() { startActivity(to ? i.setPackage(pkg) : Intent.createChooser(i, "分享")); } });
                return to ? "ok" : "chooser";
            } catch (Throwable t) { return "fail"; }
        }
        /** 大檔分段寫入暫存再分享（圖片包）。一次只處理一個檔案 */
        File big; OutputStream bigOut;
        @JavascriptInterface public synchronized boolean bigOpen(String name) { try { if (bigOut != null) bigOut.close(); big = new File(ShareFiles.dir(MainActivity.this), name.replaceAll("[^A-Za-z0-9_.-]", "_")); bigOut = new FileOutputStream(big); return true; } catch (Throwable t) { return false; } }
        @JavascriptInterface public synchronized boolean bigAdd(String b64) { try { bigOut.write(Base64.decode(b64, Base64.DEFAULT)); return true; } catch (Throwable t) { return false; } }
        @JavascriptInterface public synchronized boolean bigShare(final String mime) { try { bigOut.close(); bigOut = null; final Uri u = ShareFiles.uri(MainActivity.this, big); ui(new Runnable() { public void run() { Intent i = new Intent(Intent.ACTION_SEND).setType(mime).putExtra(Intent.EXTRA_STREAM, u).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION); i.setClipData(ClipData.newRawUri("file", u)); startActivity(Intent.createChooser(i, "儲存或分享")); } }); return true; } catch (Throwable t) { return false; } }
        @JavascriptInterface public String freeSpace() { return String.valueOf(getCacheDir().getUsableSpace()); }
        /** 圖片存到相簿（圖片／髮型試衣間）；share＝true 時不存相簿，只開分享選單 */
        @JavascriptInterface public boolean shareImg(String b64, String name, final String text, boolean share) {
            try {
                byte[] data = Base64.decode(b64, Base64.DEFAULT);
                name = name.replaceAll("[\\\\/:*?\"<>|\\x00-\\x1f]", "_");
                if (share) {
                    File f = new File(ShareFiles.dir(MainActivity.this), name);
                    OutputStream o = new FileOutputStream(f); o.write(data); o.close();
                    final Uri u = ShareFiles.uri(MainActivity.this, f);
                    ui(new Runnable() { public void run() {
                        Intent i = new Intent(Intent.ACTION_SEND).setType("image/png").putExtra(Intent.EXTRA_STREAM, u).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                        if (text != null && !text.isEmpty()) i.putExtra(Intent.EXTRA_TEXT, text);
                        i.setClipData(ClipData.newRawUri("image", u));
                        startActivity(Intent.createChooser(i, "分享"));
                    } });
                    return true;
                }
                if (Build.VERSION.SDK_INT < 29) return false;   /* Android 9 以下不支援直接存相簿，請用分享 */
                ContentValues cv = new ContentValues();
                cv.put(MediaStore.Images.Media.DISPLAY_NAME, name);
                cv.put(MediaStore.Images.Media.MIME_TYPE, "image/png");
                cv.put(MediaStore.Images.Media.RELATIVE_PATH, "Pictures/" + getString(R.string.app_name));
                Uri uri = getContentResolver().insert(MediaStore.Images.Media.EXTERNAL_CONTENT_URI, cv);
                if (uri == null) return false;
                OutputStream os = getContentResolver().openOutputStream(uri); os.write(data); os.close();
                return true;
            } catch (Throwable t) { return false; }
        }

        private void ui(final Runnable r) { runOnUiThread(new Runnable() { public void run() { try { r.run(); } catch (Throwable t) { Toast.makeText(MainActivity.this, "這支手機無法執行這個動作", Toast.LENGTH_SHORT).show(); } } }); }
    }
}
