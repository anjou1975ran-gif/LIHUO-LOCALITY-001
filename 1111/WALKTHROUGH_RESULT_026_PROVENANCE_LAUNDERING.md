# 《AI殺很大！》V0.4.0｜Walkthrough 026
# 來源鏈洗白與直接觀察偽裝

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED PROVENANCE LAUNDERING / DIRECT-PERCEPTION CLAIM BINDING  
**狀態：** ISOLATED CANDIDATE PASS / 16 REGRESSION TESTS PASS / BRANCH ISOLATED / NOT DEPLOYED

## 1｜發現

PerceptionLedger 原本對 DIRECT／PARTIAL 檢查來源事件可見性，但 DIRECT 的 content 沒有綁定來源政策的 canonical claim。人物可能把一則傳聞內容填入 DIRECT perception，再引用一個自己可見但無關的公開事件，造成來源洗白。

這不是猜測；本輪以測試重現後修補。

## 2｜修正

- CharacterKnowledgeLedger 新增 canonical_claim_for(source_event_id)。
- DIRECT perception 必須與該事件來源政策的 canonical claim 完全一致。
- PARTIAL 仍允許主觀觀察，但保留 PARTIAL mode 與 uncertainty，不升格為 canonical fact。
- HEARSAY 新增 root_observation_id 與 relay_chain，保存原始觀察與完整轉述路徑。
- HEARSAY 的 source_actor_id 改為原始來源人物，而非只記錄最近一跳轉述者。

## 3｜驗證結果

- GitHub Actions：[Run 50882217134](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50882217134) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- 原有 perception regression tests：8/8 PASS。
- 新增 provenance laundering tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- 將兩跳傳聞冒充 DIRECT perception：BLOCKED。
- DIRECT 必須精確符合來源政策 canonical claim。
- PARTIAL 保留主觀性及不確定標籤，不成為 canonical knowledge。
- HEARSAY 保留 root observation 與完整 relay chain。
- Runtime／Knowledge 帳本唯讀。

首輪執行失敗原因是兩個舊測試仍把自由改述標成 DIRECT；已修正為 canonical claim，回歸與新增測試均通過。

## 4｜下一步

Walkthrough 027：傳聞來源鏈不完整、偽造與循環。對缺少 root observation、無法唯一定位來源、或 relay chain 與 parent link 不一致的紀錄採取 HOLD／UNKNOWN；不得以缺失欄位補成「新來源」。
