# ディメンション凸ラバース!! 小米手環10 簡體中文移植

將 CRYSTALiA（クリスタリア）之視覺小說《ディメンション凸ラバース!!》（超次元戀人!!）移植為小米手環 10 Vela JS 快應用之簡體中文版本。
共 5 條獨立安裝包：櫻線、華淡線、索菲亞線、水仙線、te線。

- 目標裝置：小米手環 10（336×480，`designWidth: 212`）
- 引擎殼：基於 [sabbatofthewitch-vela](https://github.com/qihe114514/sabbatofthewitch-vela) 小米手環 10 分支清洗後而 Vela 視覺小說引擎殼
- 應用名統一為原日文名：`ディメンション凸ラバース!!`（以包名區分線路）
- 移植製作：[github:@YJYAWA](https://github.com/YJYAWA)（QQ: 2104694394）

---

## 版權聲明與開源許可（請先閱讀）

- **原作**：遊戲《ディメンション凸ラバース!!》之原作及版權方為 **CRYSTALiA（クリスタリア）**（AMUSE CRAFT 旗下品牌）。
- **美術資源與劇本檔案**：本儲存庫內所包含之美術資源（背景、CG、立繪及表情差分等全部圖像資源，位於 `apps/*/src/common/{bg,ev,sd,images}`）以及劇本檔案（劇情文本與場景腳本 `apps/*/src/common/scn`、`apps/*/src/common/runtime`），**版權均歸原作者 CRYSTALiA（クリスタリア）所有**，**不屬於**本儲存庫之 MIT 開源範圍。
  此等素材僅用於個人學習、交流與已持有原版遊戲使用者之非官方移植展示，**禁止任何形式之商業用途、二次分發或公開傳播**。若權利人提出異議，將立即刪除相關內容焉。
- **其餘部分**：除上述美術資源與劇本檔案外之全部程式碼（快應用移植／適配程式碼、建置與資源處理工具腳本等）採用 **[MIT License](LICENSE)** 開源。
- 引擎殼部分源自 [qihe114514/sabbatofthewitch-vela](https://github.com/qihe114514/sabbatofthewitch-vela)（MIT），其原始版權聲明見 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
- 漢化文本來源：二階堂真紅個人機翻漢化之DeepSeek v4-flash 初翻 + Qwen3.6-plus 校對 簡體中文補丁。
- 本專案為非官方移植，與原版權方無涉；原作包含 R18 內容，請在符合當地法律法規及年齡限制之前提下使用，下載後請於 24 小時內刪除之。

## 移植說明

- **劇本**：透過反編譯並靜態提取／校驗原引擎 Lua 腳本，結合最小位元組碼 VM 快照還原 5 條線路完整劇情（含共通線），按章節拆分為 JSON 場景腳本，不壓縮劇本以控制執行記憶體（≤ 2 MiB）。
- **圖片**：背景 JPEG 自適應柔化並限制 ≤ 3000 位元組；CG 先旋轉／裁切為 336×480，再 `GaussianBlur(0.5)` + JPEG quality 70（4:2:0）；立繪為無損真彩 RGBA PNG（396×492，保持原始比例、居中、不自動拉伸）。按相似度做基礎去重（背景／立繪 ≤ 1%，CG ≤ 5%）以控制體積。
- **立繪**：引擎限制單次僅顯示一個立繪，按當前說話人顯示對應立繪並居中、保持比例。
- **CG 鑑賞**：單組「全部CG」分頁展示（每頁 12 項），防止列表過長崩潰。
- **主頁／圖示／關於頁**：主頁僅顯示封面圖；關於頁寫明原版名稱、移植作者、漢化來源、免責聲明與 R18 警告。

## 目錄結構

```
apps/
  sakura/  樱线   （package.json + src/，可独立构建的快应用工程）
  kadan/   华淡线
  sophia/  索菲亚线
  suisen/  水仙线
  te/      真结局
tools/     移植流程工具脚本（Python）
  extract_story.py          静态提取各线路剧本
  vm_trace.py               最小字节码 VM（快照/选项自动选择）
  te_snapshots.py           TE 快照
  route_snapshots.py        逐句资源快照
  full_route_snapshots.py   五线（含共通线）完整快照
  prepare_route_data.py     静态剧本与 VM 快照对齐 → 线路数据
  extract_route_assets.py   从游戏 pac 解包原始图片
  process_route_assets.py   图片处理（背景/CG/立绘）
  assemble_route_apps.py    组装五个独立快应用工程
  verify_apps.py            构建前预检（引用、文件数、体积、多余文件）
  build_te_data.py / make_route_samples.py / make_five_ideas*.py 等辅助脚本
```

## 構建

每個 `apps/<route>/` 為獨立之 Vela 快應用工程（基於 aiot-toolkit 2.0.5）：

```sh
cd apps/te
npm install          # 安装 aiot-toolkit 2.0.5
npm run build        # 等价于 aiot build，产物输出至 dist/
```

亦可直接使用 aiot CLI：`node_modules/.bin/aiot build`。

## Last
If you want to SELL this, make sure your families were dead(為什麼有這麼多袁世凱啊)