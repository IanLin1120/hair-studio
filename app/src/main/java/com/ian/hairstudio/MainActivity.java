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
import java.util.HashMap;

/**
 * 髮型試衣間：assets/index.html 以 https://app.local/ 載入 WebView，原生端用 NB 提供震動、更新、分享、圖示、方向。
 * 沿用棋樂無窮的外殼架構重新整理；棋類引擎、語音、好友通知都沒有帶過來。
 */
public class MainActivity extends Activity {
    static final String HOST = "app.local";
    static final int ICONS = 7;
    static final int PAPER = Color.parseColor("#efe5d3");
    static MainActivity cur;

    WebView web;
    FrameLayout root;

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
        s.setAllowContentAccess(false);
        s.setSupportZoom(false);
        s.setTextZoom(100);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        web.addJavascriptInterface(new Bridge(), "NB");
        web.setWebViewClient(new Client());
        web.loadUrl("https://" + HOST + "/index.html");
    }

    @Override protected void onResume() { super.onResume(); if (web != null) web.onResume(); fastDisplay(); }
    @Override protected void onPause() { super.onPause(); if (web != null) web.onPause(); }
    @Override protected void onDestroy() { if (cur == this) cur = null; super.onDestroy(); }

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
        if (p.endsWith(".webp")) return "image/webp";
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
                InputStream in = getAssets().open(p.substring(1));
                String m = mime(p);
                WebResourceResponse res = new WebResourceResponse(m, m.startsWith("image/") ? null : "utf-8", in);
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
