# 《AI殺很大！》V0.4.0｜Walkthrough 026
# 來源鏈洗白與直接觀察偽裝

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED PROVENANCE LAUNDERING / DIRECT-PERCEPTION CLAIM BINDING  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / BRANCH ISOLATED / NOT DEPLOYED

## 1｜發現

PerceptionLedger 原本對 DIRECT／PARTIAL 檢查來源事件可見性，但 DIRECT 的 content 沒有綁定來源政策的 canonical claim。人物可能把一則傳聞內容填入 DIRECT perception，再引用一個自己可見但無關的公開事件，造成來源洗白。

這不是猜測；本輪以測試重現後修補。

## 2｜修正

- CharacterKnowledgeLedger 新增 canonical_claim_for(source_event_id)。
- DIRECT perception 必須與該事件來源政策的 canonical claim 完全一致。
- PARTIAL 仍允許主觀觀察，但保留 PARTIAL mode 與 uncertainty，不升格為 canonical fact。
- HEARSAY 新增 root_observation_id 與 relay_chain，保存原始觀察與完整轉述路徑。
- HEARSAY 的 source_actor_id 改為原始來源人物，而非只記錄最近一跳轉述者。

## 3｜驗證狀態

Runner 尚未完成前不宣稱 PASS。預定驗證：
- compileall；
- 原有 perception regression tests；
- 8 個 provenance laundering tests；
- clean-process walkthrough；
- rumor-as-direct 攻擊阻擋；
- direct claim/source binding；
- partial perception 保持不確定；
- hearsay root 與 relay chain 保真；
- Runtime／Knowledge 唯讀。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 027：傳聞來源鏈不完整、偽造與循環。對缺少 root observation、無法唯一定位來源、或 relay chain 與 parent link 不一致的紀錄採取 HOLD／UNKNOWN；不得以缺失欄位補成「新來源」。
