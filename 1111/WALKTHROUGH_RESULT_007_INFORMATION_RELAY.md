# 《AI殺很大！》V0.4.0｜Walkthrough 007
# 資訊轉述、保密授權與謠言來源鏈

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED INFORMATION RELAY / PROVENANCE / NO-SAVE  
**狀態：** ISOLATED CANDIDATE PASS / 7 TESTS PASS / MAIN NOT MODIFIED / NOT DEPLOYED

## 1｜問題

Walkthrough 006 已建立人物各自的知情視圖，但若人物能把知道的資訊任意轉交他人，私人資訊仍可能透過社交網絡外洩。另一方面，人物轉述時也可能加入解釋、遺漏或扭曲；這類轉述不能自動升格為已驗證事實。

## 2｜實作

擴充 Character Knowledge：
- 每個來源政策可列出明確授權的 relay actor → recipient 配對。
- Relay actor 必須先在自己的知情視圖中持有該 fact。
- Exact relay 必須逐字保留 canonical claim。
- 接收者的 observation 保留原始 source event、轉述者及 parent observation ID，支援多跳來源鏈。
- 未授權轉述拒絕。
- Paraphrase／distorted 不寫入 verified knowledge；另存為 InformationRumor，包含原始事件、轉述者、接收者、parent observation、轉述內容、轉換類型及不確定性標記。
- Rumor 不可被當成 verified fact 或直接作為既有 belief basis。

## 3｜測試場景

主人先知道公開介紹事件，再將原始資訊精確轉述給陪席姑娘，陪席姑娘再轉述給玩家。來源與兩段轉述鏈必須可追溯。

私人商業糾紛雖然主人知道，但沒有明確 relay 授權，因此不得轉給玩家。

另一條路徑允許主人以 paraphrase 方式轉述，但接收者只能得到 rumor，不會把它當成已驗證知識。

## 4｜驗證結果

- GitHub Actions：[Run 50802947672](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50802947672) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：7/7 PASS。
- Clean-process walkthrough：PASS。
- Exact relay chain：npc-host → npc-companion → player；兩段 parent observation ID 均正確銜接，原始 source event 保留。
- 未授權私人資訊轉述：BLOCKED。
- Paraphrase：另存為 rumor，不升格為 verified knowledge。
- World Runtime event ledger unchanged；沒有正式 SAVE、沒有 MAIN 修改、沒有部署。

## 5｜下一步

若本輪通過，Walkthrough 008：誤聽、觀察角度、來源可信度與人物記憶修正。要能表示「聽到的版本」與「實際發生的事」不同，且新證據可以修正人物認知，但不能改寫原始世界事件。
