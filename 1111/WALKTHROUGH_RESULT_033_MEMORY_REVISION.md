# 《AI殺很大！》V0.4.0｜Walkthrough 033
# 人物記憶修訂、遺忘與錯誤記憶修正

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** ISOLATED CANDIDATE PASS / 8 TESTS PASS / NOT DEPLOYED

## 研究問題

記憶可以修正或遺忘，但不能改寫歷史事件。新證據可以促使人物修訂自己的回憶；不同人物仍可保有不同版本。遺忘應是可追溯的記憶狀態變化，而不是刪除世界事件或抹去他人記憶。

## 實作

新增 `memory_revision_033.py`：
- 每個人物對每段歷史有自己的修訂鏈。
- 修正記憶必須引用該人物自己持有、且來源對應同一歷史事件的 observation。
- 新修訂 supersede 舊版本，但舊敘述保留。
- 忘記建立 FORGOTTEN tombstone，不刪除原記憶版本。
- 遺忘後不可直接以修正操作恢復，避免將忘記當作任意覆寫。
- 原始 World Runtime event 不變。

## 驗證結果

- GitHub Actions：[Run 50887858666](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50887858666) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- 修訂保留舊記憶內容與版本鏈。
- 修正要求當事人持有、且來源對應同一歷史事件的證據。
- 忘記建立 FORGOTTEN tombstone，不刪除先前記憶紀錄。
- 非當事人、跨事件證據及錯誤信心值均遭拒。
- World Runtime 事件與版本不變。

第一輪測試發現測試夾具試圖讓未獲授權的人物讀取私人事件；已改用有權讀取該事件的主人作為測試人物，測試現在檢查真正的跨事件證據錯配，而不是存取權錯誤。

## 下一步

Walkthrough 034：人際關係的場景呈現與社交決策。把記憶、承諾、保密與互惠資料接入飯局人物的可見行為，但不讓人物直接讀取他人私有記憶或內部狀態。
