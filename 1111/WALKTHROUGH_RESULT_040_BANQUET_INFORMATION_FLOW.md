# 《AI殺很大！》V0.4.0｜Walkthrough 040
# 上海飯局：資訊不對稱與情報傳遞

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** ISOLATED CANDIDATE PASS / 10 TESTS PASS / NOT DEPLOYED

## 目標

建立公開場景資訊、私下談話與經授權傳遞的最小飯局 fixture，確認每個人物只知道自己實際觀察或獲授權接收的資訊。

## 實作

新增 `banquet_information_flow_040.py`：
- 公開介紹可由指定場景人物各自觀察。
- 私下商業糾紛只對來源政策授權的人物開放。
- exact relay 必須存在明確 relay edge，並保留來源觀察 provenance。
- paraphrase 以 rumor 記錄，不能提升成 verified fact。
- Knowledge layer 不修改 World Runtime。

## 驗證結果

- GitHub Actions：[Run 50896135845](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50896135845) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：10/10 PASS。
- Clean-process walkthrough：PASS。
- Public introduction：各指定人物可各自觀察。
- Private dispute：host 可見；companion 不可見。
- Rumor：保留不確定性，未提升為 verified fact。
- Authorized exact relay：取得來源與 relay provenance，接收者才看見該事實。
- Runtime：未改變；Knowledge ledger source integrity：PASS。
- SAVE：NONE；MAIN modification：NONE；deployment：NONE。

首輪 Runner 找出 relay policy singleton tuple 缺少逗號，造成授權邊未正確形成；修正 fixture 後第二輪通過。

## 限制

目前是固定 fixture，不含完整飯局地圖、人物長期學習、聲音/視線傳感器模擬或持久 SAVE。
