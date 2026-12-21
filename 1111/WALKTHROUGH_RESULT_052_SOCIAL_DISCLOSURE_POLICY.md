# 《AI殺很大！》V0.4.0｜Walkthrough 052
# 上海飯局：社交場合與情報披露權限

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / ISOLATED / NOT DEPLOYED

## 目標

區分資訊擁有者、來源、類別、接收對象與社交場合。公開資訊可在公開場合分享；個人與商業資訊必須有資訊擁有者明確授權，且授權需同時限定接收者、場合及場地。未知授權預設 HOLD；熟悉度與信任不得替代授權。

## 實作

新增 `social_disclosure_policy_052.py`：
- 場景：PUBLIC_TABLE、PRIVATE_FOLLOWUP、BUSINESS_MEETING。
- 資訊類別：PUBLIC、PERSONAL、BUSINESS、SENSITIVE。
- 資訊項目保留 owner、source、provenance 狀態。
- 授權保留 owner、item、recipient、allowed settings、venues、explicit consent、status。
- 決策：ALLOW、HOLD、DENY。
- 無授權、未知授權、場景超範圍、錯誤接收者或未驗證來源均不披露。
- 明確拒絕為 DENY；其他未知/不匹配狀況 HOLD。
- 不使用 relationship trust/familiarity 作為授權依據。
- Runtime 只讀；不寫入 SAVE。

## 驗證

預定 compileall、13 項單元測試與 clean-process walkthrough。Runner 完成前不宣稱 PASS。

## 限制

目前 grant 是由上游可信授權來源提供的結構化資料；本模組不自行推定同意、不建立授權，也不連接正式上海飯局 Runtime。
