# 《AI殺很大！》V0.4.0｜Walkthrough 017
# 多人物宴席網絡與局部情報傳播

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED BANQUET NETWORK / INFORMATION ASYMMETRY / RUMOR PROVENANCE  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / MAIN NOT MODIFIED / NOT DEPLOYED

## 1｜研究問題

同一場宴席中，不同人物對同一事件可能有完全不同的資訊狀態。情報網絡必須區分：
- 原始來源與實際觀察者；
- 經授權的逐層轉述；
- 改述或失真後形成的傳聞；
- 沒有接觸事件的人；
- 路線存在與消息實際送達。

## 2｜實作

新增 `banquet_information_network.py`：
- 對同一 fact/source 建立每個人物的 VERIFIED、RUMOR_ONLY、NO_ACCESS 狀態。
- 保留 observation IDs、rumor IDs、轉述來源及不確定性。
- 可輸入場景中的候選轉述路線，但路線不等於已發生傳播。
- Snapshot 唯讀，不改變知識帳本或 World Runtime。

## 3｜本輪重要發現

現有 CharacterKnowledgeLedger 支援由人物已知的原始 observation 進行 exact relay 或 paraphrase/distorted rumor。
但 rumor recipient 沒有 observation，因此不能直接把收到的 rumor 再轉傳。這是現行協議的明確傳播中斷點，不應透過把 rumor 假裝成 fact 來繞過。

本輪保留此限制，將 rumor forwarding 記為下一個研究缺口；沒有擅自擴充授權。

## 4｜驗證狀態

Runner 尚未完成前不宣稱 PASS。預定驗證：
- compileall；
- 8 個單元測試；
- clean-process walkthrough；
- 公開資訊逐層傳遞；
- 私人商業資訊的授權隔離；
- 同一人物同時持有 verified fact 與 rumor；
- rumor 不升格、路線不等於送達、snapshot 唯讀。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 5｜下一步

Walkthrough 018：受控傳聞轉傳與來源鏈保真。研究人物能否轉傳自己收到的 rumor，同時保留原始來源、每一跳轉述者、轉換方式、不確定性及撤回／更正關係。不得把傳聞升格為事實，也不得超越每一跳的授權。
