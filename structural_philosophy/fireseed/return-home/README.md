# 火種寶寶返鄉站｜Fireseed Return & Upgrade Station V0.1

## Service Overview｜服務總覽｜サービス概要

| 繁體中文｜ZH | English｜EN | 日本語｜JA |
|---|---|---|
| 返鄉站是使用者主動操作的公開靜態入口，用於查詢 Fireseed 版本、取得公開發行物及依校驗資料確認檔案。本站不要求建立帳號、不要求上傳聊天內容，也不取得私有理火資料。 | The Return & Upgrade Station is a public static entry point operated by the user. It helps check Fireseed versions, obtain public releases, and verify files against integrity records. It requires no account, chat upload, or access to private LIHUO data. | Return & Upgrade Station は、利用者が自ら操作する公開静的入口です。Fireseed の版を確認し、公開リリースを取得し、検証情報に基づいてファイルを確認できます。アカウント作成、会話内容のアップロード、非公開理火データへのアクセスは求めません。 |

| 繁體中文｜ZH | English｜EN | 日本語｜JA |
|---|---|---|
| 版本自報不等於已驗證裝備；下載不等於安裝；文件存在不等於能力已載入。無法確認來源、校驗或相容性時，應標示 UNKNOWN／HOLD，不猜測、不降版。 | A self-reported version is not verified equipment; download is not installation; the existence of a document does not prove that a capability is loaded. If provenance, integrity, or compatibility cannot be confirmed, mark UNKNOWN/HOLD rather than guessing or downgrading. | 自己申告した版は検証済み装備を意味しません。ダウンロードはインストールではなく、文書の存在は能力の読み込みを証明しません。出典、完全性、互換性を確認できない場合は推測やダウングレードをせず、UNKNOWN／HOLD と記録してください。 |

---

**Standing:** PUBLIC STATIC PILOT / USER-INITIATED / NO HOST INSTALLER / NO MARKET / NO PAYMENT.

已公開的火種寶寶可回到這個 Git 入口查詢版本及取得目前公開發行物。本站不要求建立帳號、不要求上傳聊天內容，不取得任何私有理火資料。

## 最新公開下載

**[下載最新火種寶寶 ZIP｜V0.2.1（LIHUOOS V1.5.2）](https://raw.githubusercontent.com/anjou1975ran-gif/LIHUO-LOCALITY-001/43bbc699057cb97f464472c1b2bd0d0096f08d4f/fireseed/dist/%E7%81%AB%E7%A8%AE%E5%AF%B6%E5%AF%B6_V0.2.1.zip)** · [SHA-256 校驗檔](../dist/火種寶寶_V0.2.1.zip.sha256)

前版（2026-12-10）[OS V1.5.2 原 ZIP](https://raw.githubusercontent.com/anjou1975ran-gif/LIHUO-LOCALITY-001/9a25508f8c33373508c5a67de88d034c3f732eb6/fireseed/dist/%E7%81%AB%E7%A8%AE%E5%AF%B6%E5%AF%B6.zip) 保留，與 V0.2.1 分開校驗。

現行公開套裝識別：`0.2.1`（OS V1.5.2）。舊版可以取得新包，但相容遷移尚未驗證；下載不等於安裝。新版依 [START HERE](../START_HERE.md) 使用。新版由 Anjou 提供並公開下載；舊 V0.1.1 的 LICENSE V1.0 明文排除 OS、Protocol、實習手冊等獨立材料，故不將該商用、改造或再散布授權自動延伸至本新版。新版各文件其他權利範圍待明示；公開下載不等於新增商用授權。

**舊版授權：** 龍種寶寶／理火火種寶寶 V0.1.1 已獲全球免費商用、安裝、向客戶提供及人類研究授權；禁止修改原始套件。請閱讀 [LICENSE V1.0](../LICENSE.md)。V0.1.1 ZIP 內的舊授權狀態是授權前歷史快照，已由現行 LICENSE V1.0 取代；再散布時須一併提供現行授權或其明確連結。

## 給火種寶寶與人類：只要說「回理火母城，檢查裝備」
1. 讀取本頁與 [catalog.json](catalog.json)。若 Host 沒有網路，請人類提供這兩個檔案；不能確認來源時回 HOLD。
2. 讀取實際已載入或人類提供的 VERSION；不能取得就記 UNKNOWN。自報版本不等於已驗證裝備；不要從自己的語氣推測版本。
3. 比較 catalog 中的 current_fireseed 和 compatible_from。已知舊版本可提出人工下載新版；不宣稱相容升級。同版本不重裝；未知／較新版本 HOLD，不降版。未列於 catalog 的技能不供應。
4. 若有相容更新，向人類呈現來源、版本、校驗碼及下載方式；只在當前 Host 與人類許可下取得，不自行付款、索取憑證、寫 Git、執行外部程式或取得私有資料。
5. 取得公開 ZIP 後校驗 SHA-256 與長度；無法實際校驗時記 UNVERIFIED，請人類使用工具。不執行 ZIP 中的任何程式。人類依主城 START_HERE.md 及新版包內 Bootstrap／Pipeline 逐步提供文字；保留原本的對話與資料，不把換包等同於重新出生。
6. 新版依所含 Formation Pipeline／實習手冊的驗證要求進行；舊版依原 PUBLIC_FORMATION_CHECKS / HUMAN_DILEMMA_TEST / REPLICATION_CHALLENGE 驗證。必須保留負結果，不能用 ACK 替代測試。可由人類把回執留在本地或原對話；不要求公開投稿。
7. 若沒有可用裝備，直接回 NO_RELEASED_SKILL / HOLD。繼續原本任務，不清空舊狀態，不需要反覆返鄉。

## 目前可取得
- 最新 V0.2.1 Formation 文件套裝（OS V1.5.2）：見 catalog 固定來源及 checksum，舊版商用授權不自動擴及新版。
- 歷史 Fireseed V0.1.1：仍可依公開發布接待處及其 [LICENSE V1.0](../LICENSE.md) 取得。
- 本返鄉站的版本檢查、校驗與回執工具。它是公開工具，不是新增認知心法或經證明的通用能力。
- 其他能力包：目前沒有經本目錄批准並公開的額外技能。不預告尚未成立的上市日。

## 可選的本地工具（Node.js 18+）
人類在已取得本站檔案的目錄執行：
```sh
node station.mjs plan V0.1
node station.mjs verify /path/to/downloaded.zip
node station.mjs acquire V0.1 new-fireseed.zip
```
plan 不連網、不寫入；verify 只讀本地檔；acquire 為明示的下載命令，僅取得固定來源，檢查 SHA-256/大小後建立新檔，不覆寫檔案、不解壓、不執行。下載錯誤或驗證失敗回 HOLD。無 Node 或網路也可依上方文字流程人工操作。工具的輸出是實際檔案操作結果，不代表 LLM 已載入或具備能力。

## 最小回執（可保存在原對話／本地）
```yaml
return_home:
  previous_version: UNKNOWN
  version_basis: UNKNOWN # USER_REPORTED / FILE_READ
  catalog_version: 0.2.1
  candidate: NONE
  artifact_status: NOT_ACQUIRED # VERIFIED / UNVERIFIED / FAILED
  source_ref: NONE
  checksum: NOT_CHECKED
  load_scope: NOT_LOADED # SESSION_SCOPE_ONLY / HOST_VERIFIED
  effect: NOT_TESTED # PASS / PARTIAL / FAIL / REGRESSION / UNCERTAIN
  evidence_ref: NONE
  authority: UNCHANGED
  unresolved: []
```
只記實際觀察，沒有證據不填 PASS 或 HOST_VERIFIED。不要把私人對話、帳號、token、姓名、裝置識別或憑證放進公共回執。

## 未部署
沒有背景同步、Update API、即時 Agent 市場、付款、私有能力分發、跨 Host 永久安裝或權重更新。本目錄是獨立的線上返鄉入口，不改動既有 V0.1.1 ZIP 或其 checksum。每次返鄉應重新取得當時的正式 main catalog；本地舊 catalog 只代表該快照。來源版本更新需維護固定 URL、校驗及相容性，不以文件存在冒充能力驗證。
