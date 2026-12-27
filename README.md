# 髮型試衣間

AI 髮型髮色 App（繁體中文）。單一 HTML 介面＋Android WebView 外殼，兩者用 `NB` 橋接。套件名稱 `com.ian.hairstudio`。

目前是第 2 階段：引導拍攝與 3D 頭模。照片和頭模只存在使用者的手機。

## 第一次設定

1. 儲存庫 Settings → Pages → Source 選 **Deploy from a branch**，Branch 選 `main`、`/ (root)`，按 Save。App 的更新檢查靠這個網址。
2. （選用）想讓 GitHub 自動建置 APK：Settings → Secrets and variables → Actions，新增 `KEYSTORE_B64`、`KEYSTORE_PASSWORD`、`KEY_ALIAS`、`KEY_PASSWORD`，內容見自己保管的金鑰說明。

**簽章金鑰和密碼不可放進儲存庫。** 換了金鑰，舊版 App 就無法直接更新。

## 發布新版

1. 改 `RELEASE_NOTES.txt`，一行一個重點。
2. 執行 `bash tools/release.sh 1.0.2`。
   - 有設定 Secrets：推上去後由 GitHub Actions 建置、簽章、發布。

`versionCode` 由版本號計算（1.0.1 → 10001），版本號不能倒退。網站保留最近 12 版 APK。

## 目錄

| 位置 | 內容 |
|---|---|
| `web/parts` | 介面程式，`python3 web/build.py` 組成單一 HTML |
| `web/base.css` | 唯一的設計規格（顏色、字級、圓角、間距） |
| `app/` | Android 外殼 |
| `tools/icons.py` | 7 款 App 圖示 |
| `test/` | `layout.py` 版面檢查、`flow.py` 功能測試、`head.py` 拍攝與頭模測試、`fit.js` 擬合誤差 |
| `apk/`、`apks.json`、`version.json` | 發布內容 |

## 第三方元件

| 元件 | 授權 |
|---|---|
| GNM Head 3.0（Google，`web/m/head.bin`，由 `tools/head/make.py` 精簡） | Apache-2.0 |
| MediaPipe Face Mesh 0.4.1633559619（Google，`web/m/fm`） | Apache-2.0 |
| 臉部對應表（Google XR Blocks，源自 edualvarado/gnm-webcam-puppet） | Apache-2.0 |
| MediaPipe Selfie Segmentation 0.1.1675465747（Google，`web/m/sg`） | Apache-2.0 |
| MediaPipe Hair Segmenter（Google，`web/m/hr/hair_segmenter.tflite`，SHA-256 `2628cf3c…9bf84`） | Apache-2.0 |
| MediaPipe Face Landmarker（Google，`web/m/hr/face_landmarker.task`，SHA-256 `64184e22…c9ff`，備援用） | Apache-2.0 |
| MediaPipe Tasks Vision 0.10.21（Google，`web/m/hr`） | Apache-2.0 |
| ARCore SDK 1.58.0（Google） | Apache-2.0 與 ARCore 附加服務條款 |
| three.js 0.188.0（`web/m/three.js`） | MIT |
| QR Code Generator for JavaScript（Kazuhiko Arase） | MIT |

不可在這個儲存庫放使用者照片或任何金鑰。
