# 《AI殺很大！》V0.4.0｜Walkthrough 033
# 人物記憶修訂、遺忘與錯誤記憶修正

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / ISOLATED / NOT DEPLOYED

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

## 驗證

預定 compileall、8 項單元測試及 clean-process walkthrough。Runner 完成前不宣稱 PASS。

## 下一步

Walkthrough 034：人際關係的場景呈現與社交決策。把記憶、承諾、保密與互惠資料接入飯局人物的可見行為，但不讓人物直接讀取他人私有記憶或內部狀態。
