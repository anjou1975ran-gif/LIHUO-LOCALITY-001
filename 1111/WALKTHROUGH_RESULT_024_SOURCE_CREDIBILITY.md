# 《AI殺很大！》V0.4.0｜Walkthrough 024
# 來源可信度、人物利害與未裁決事實

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED SOURCE CREDIBILITY / ACTOR-LOCAL ASSESSMENT / NO AUTOMATIC TRUTH VERDICT  
**狀態：** ISOLATED CANDIDATE PASS / 8 TESTS PASS / BRANCH ISOLATED / NOT DEPLOYED

## 1｜結構決定

判斷消息來源時，至少分開：
- 對來源過往可靠性的證據；
- 評估者與來源的關係信任；
- 來源對此事的利益位置；
- 具體利益衝突程度；
- 評估者自己的信心與理由。

來源有利害，不等於來源必然說謊；來源受信任，也不等於這次說法必然為真。角色立場不得直接裁決事實。

## 2｜實作

新增 `source_credibility.py`：
- 每個人物獨立建立來源可信度評估。
- reliability_evidence、relationship_trust、incentive_position、conflict_of_interest、confidence 分軸保存，不合成單一真假分數。
- 證據必須引用該人物自己持有的 observations。
- 同一來源、同一 claim 可以存在不同人物的不同評估。
- 評估修訂 append-only，必須接續最新版本。
- ClaimStatus 固定為 UNRESOLVED；本模組不作真假裁決。

## 3｜驗證結果

- GitHub Actions：[Run 50881360500](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50881360500) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- player 與 npc-senior-guest 對同一來源／claim 建立不同的關係信任、利益位置及利益衝突評估。
- 評估必須引用各自持有的 observation；借用他人觀察遭拒。
- 利益衝突不會自動導出謊言或真假結論。
- 所有 claim_status 保持 UNRESOLVED。
- 修訂鏈 append-only；Runtime ledger 有效且未變更。

本輪僅隔離分支；沒有正式 SAVE；沒有部署。

## 4｜下一步

Walkthrough 025：多來源交叉佐證與證據獨立性。三個人重複同一個原始消息，不代表三份獨立證據；必須追蹤共同來源、轉傳鏈、共同利益與資訊污染，避免把回音室誤算成多源驗證。
