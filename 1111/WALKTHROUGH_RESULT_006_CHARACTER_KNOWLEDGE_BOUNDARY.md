# 《AI殺很大！》V0.4.0｜Walkthrough 006
# 人物知情視圖、資訊來源與私人關係邊界

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED KNOWLEDGE PROJECTION / SOURCE-PROVENANCE / NO-SAVE  
**狀態：** ISOLATED CANDIDATE PASS / 8 TESTS PASS / MAIN NOT MODIFIED / NOT DEPLOYED

## 1｜結構決定

World Runtime 記錄世界事件；Character Knowledge 記錄各人物實際取得的資訊；Character Belief 記錄人物基於已知事實形成的解釋。三者不可合併。

LLM 能讀取完整場景上下文，不代表場景人物都能讀取相同資訊。知情權必須由事件來源政策明確授權，不能由模型上下文推定。

## 2｜實作

新增 `character_knowledge.py`：
- Knowledge source 必須對應已存在的 World Runtime event。
- 每個來源具有 fact ID、canonical claim、visibility 與 authorized observers。
- PUBLIC 可供世界角色觀察；PARTICIPANTS／PRIVATE 僅限明確授權名單。
- Observation 僅寫入該 actor 自己的知情視圖。
- Claim 必須與來源政策的 canonical claim 完全一致，避免把模型看得到的內容冒充人物證據。
- Belief 與 fact 分離；belief 可為人物主觀判斷，但其 basis fact IDs 必須已在該人物自己的知情視圖中。
- 此層不修改 World Runtime，不把人物認知反寫成世界事實。

## 3｜測試場景

公開事件：主人向全場介紹新客人。  
私人事件：資深客人向主人透露一項商業糾紛；只有資深客人與主人列入授權觀察名單。

預期結果：
- 玩家、主人、陪席人物可各自觀察公開介紹事件。
- 主人與透露者可以知道私人資訊。
- 玩家與陪席人物不得取得私人資訊。
- 玩家可以形成自己的主觀判斷，但不能以未取得的私人資訊作為 belief basis。

## 4｜安全與限制

本輪的 `FactSourcePolicy` 是場景建立者提供的授權資料；目前仍是 in-memory reference prototype。尚未建立正式事件 visibility schema，也未將 observation ledger 持久化到 SAVE。資訊政策的正確性依賴上游事件分類與授權配置，不能宣稱已解決所有旁觀者、傳聞、誤聽、推理及資訊洩漏問題。

PARTICIPANTS 與 PRIVATE 本輪採相同的明確 observer allowlist 行為；未來可再細分直接參與、在場目擊、轉述與保密義務。

## 5｜驗證結果

- GitHub Actions：[Run 50802566605](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50802566605) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- 實際結果：player 只知道公開介紹；host 知道公開介紹與私人商業糾紛；companion 只知道公開介紹。
- 私人資訊越權讀取：BLOCKED。
- 以未知事實作為 belief basis：BLOCKED。
- Character Knowledge 操作後 World Runtime version 仍為 2，事件帳本未改變。

第一次 Runner 發現測試程式工作目錄 import 路徑錯誤；第二次發現一個錯誤的測試斷言（只建立資料物件卻期待例外）。兩項均依 Runner 證據修正，第三次 Runner 才完成 PASS。保留前兩次失敗紀錄，不把它們抹除。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 6｜下一增量

Walkthrough 007：資訊傳播與轉述鏈。測試人物可以合法轉述已知資訊，但不得憑空擴散私人資訊；來源、轉述者、接收者、保密限制與資訊失真必須可追溯。
