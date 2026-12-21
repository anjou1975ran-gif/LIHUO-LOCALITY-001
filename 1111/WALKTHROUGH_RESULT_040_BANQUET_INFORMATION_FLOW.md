# 《AI殺很大！》V0.4.0｜Walkthrough 040
# 上海飯局：資訊不對稱與情報傳遞

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / ISOLATED / NOT DEPLOYED

## 目標

建立公開場景資訊、私下談話與經授權傳遞的最小飯局 fixture，確認每個人物只知道自己實際觀察或獲授權接收的資訊。

## 實作

新增 `banquet_information_flow_040.py`：
- 公開介紹可由指定場景人物各自觀察。
- 私下商業糾紛只對來源政策授權的人物開放。
- exact relay 必須存在明確 relay edge，並保留來源觀察 provenance。
- paraphrase 以 rumor 記錄，不能提升成 verified fact。
- Knowledge layer 不修改 World Runtime。

## 驗證

預定 compileall、10 項單元測試與 clean-process walkthrough。Runner 完成前不宣稱 PASS。

## 限制

目前是固定 fixture，不含完整飯局地圖、人物長期學習、聲音/視線傳感器模擬或持久 SAVE。
