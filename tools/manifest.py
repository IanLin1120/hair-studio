#!/usr/bin/env python3
"""產生 AndroidManifest.xml 與 7 款圖示的資源設定"""
import os
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'app', 'src', 'main')
alias = '\n'.join(f'''        <activity-alias android:name="com.ian.hairstudio.L{i}" android:targetActivity="com.ian.hairstudio.MainActivity" android:exported="true" android:enabled="{'true' if i == 0 else 'false'}" android:label="@string/app_name" android:icon="@mipmap/ic_l{i}" android:roundIcon="@mipmap/ic_l{i}">
            <intent-filter><action android:name="android.intent.action.MAIN" /><category android:name="android.intent.category.LAUNCHER" /></intent-filter>
        </activity-alias>''' for i in range(7))
open(os.path.join(root, 'AndroidManifest.xml'), 'w', encoding='utf-8').write(f'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android" >
    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.VIBRATE" />
    <!-- 引導拍攝。沒有相機也能用相簿照片 -->
    <uses-permission android:name="android.permission.CAMERA" />
    <uses-feature android:name="android.hardware.camera" android:required="false" />
    <uses-feature android:name="android.hardware.camera.autofocus" android:required="false" />
    <uses-feature android:name="android.hardware.sensor.accelerometer" android:required="false" />
    <!-- App 內下載並安裝新版 -->
    <uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES" />
    <queries><intent><action android:name="android.intent.action.VIEW" /><data android:scheme="https" /></intent><intent><action android:name="android.intent.action.TTS_SERVICE" /></intent>
        <!-- 分享到這三個 App；沒安裝就開分享清單 -->
        <package android:name="com.google.android.apps.bard" /><package android:name="com.openai.chatgpt" /><package android:name="com.anthropic.claude" /></queries>
    <!-- allowBackup=false：臉部資料只留在手機，不讓系統自動備份到雲端 -->
    <application android:label="@string/app_name" android:icon="@mipmap/ic_l0" android:roundIcon="@mipmap/ic_l0"
        android:theme="@android:style/Theme.Material.Light.NoActionBar" android:allowBackup="false"
        android:hardwareAccelerated="true" android:largeHeap="true" android:usesCleartextTraffic="false">
        <activity android:name="com.ian.hairstudio.MainActivity" android:exported="true" android:launchMode="singleTask"
            android:configChanges="orientation|screenSize|screenLayout|smallestScreenSize|keyboard|keyboardHidden|uiMode|density"
            android:windowSoftInputMode="adjustResize">
            <!-- 接收其他 App 分享來的圖片 -->
            <intent-filter android:label="@string/app_name"><action android:name="android.intent.action.SEND" /><action android:name="android.intent.action.SEND_MULTIPLE" /><category android:name="android.intent.category.DEFAULT" /><data android:mimeType="image/*" /></intent-filter>
        </activity>
        <activity android:name="com.ian.hairstudio.ScanActivity" android:exported="false" android:screenOrientation="portrait" android:configChanges="orientation|screenSize|screenLayout|smallestScreenSize|uiMode|density" android:theme="@android:style/Theme.Material.NoActionBar" />
        <!-- ARCore 是選用：不支援的手機仍可用照片建立頭模 -->
        <meta-data android:name="com.google.ar.core" android:value="optional" />
{alias}
        <provider android:name="com.ian.hairstudio.ShareFiles" android:authorities="${{applicationId}}.share" android:exported="false" android:grantUriPermissions="true" />
    </application>
</manifest>
''')
for i in range(7):
    open(os.path.join(root, 'res', 'mipmap-anydpi-v26', f'ic_l{i}.xml'), 'w').write(f'<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android"><background android:drawable="@drawable/ic_full{i}"/><foreground android:drawable="@android:color/transparent"/></adaptive-icon>\n')
open(os.path.join(root, 'res', 'values', 'strings.xml'), 'w', encoding='utf-8').write('<?xml version="1.0" encoding="utf-8"?>\n<resources><string name="app_name">髮型試衣間</string></resources>\n')
