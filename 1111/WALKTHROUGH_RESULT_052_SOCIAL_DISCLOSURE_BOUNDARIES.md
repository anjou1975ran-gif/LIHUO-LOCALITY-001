# 《AI殺很大！》V0.4.0｜Walkthrough 052
# 上海飯局：社交場合與情報披露權限

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** LOCAL TEST PASS / 34 TESTS PASS / ISOLATED CANDIDATE / NOT DEPLOYED

## 目標

建立場景敏感的 NPC 情報披露授權。NPC 不只要知道自己知道什麼，也必須判斷當前場合、實際聽眾、披露目的、情報來源與授權範圍是否允許說出來。

## 核心資料邊界

- \`PersonalMemory\`：人物自己的私人記憶，不是可披露情報，也不能直接轉換成披露授權。
- \`Intelligence\`：有明確 item、subject、owner、source、sensitivity 與 verification 狀態的情報。
- \`DisclosureGrant\`：由情報 owner 授予，明確綁定 item、source、scene、speaker、recipient、scene scope、purpose、issued_at、expires_at 與 revoked 狀態。
- \`Scene\`：明確記錄 scene ID、場景類型、實際 audience、purpose 與 Runtime ID。

## 決策規則

1. 未驗證來源、缺少身份欄位、缺少時區資訊或場景資料不完整：HOLD。
2. PUBLIC 只有在來源已驗證且明確標記為 public record 時，才可依公開資訊處理；僅有 PUBLIC 字樣不夠。
3. 非公開情報必須有 owner 明示授權。
4. 授權必須精確匹配情報 item/source、owner、scene ID、發話者、接收對象、場景 scope 與 purpose。
5. 授權已撤回、尚未生效或已過期：HOLD。
6. 接收對象必須等於場景中除發話者以外的實際聽眾；不可在公開桌上口頭宣稱「只跟你說」來縮小實際 audience。私下談話必須建立獨立場景上下文。
7. 熟悉度、信任度、尊重程度只屬關係語境，不參與披露授權判定。
8. HOLD 使用不確認持有情報的通用回應；來源 ID、授權 ID、reason code 僅留內部 metadata。

## 實作

- \`walkthrough-052-social-disclosure-boundaries/social_disclosure_052.py\`
- \`walkthrough-052-social-disclosure-boundaries/test_social_disclosure_052.py\`

採用 deterministic fail-closed policy evaluator。沒有建立 LLM 自由判斷授權的捷徑。

## 驗證

本地 Python unittest：**34/34 PASS**。

覆蓋項目：
- 正確授權可披露；缺少授權 HOLD。
- 信任／熟悉／尊重不能升權。
- verified public record 與僅標記 PUBLIC 的差異。
- owner、item、source 不匹配。
- scene scope、scene ID、purpose 不匹配。
- grant 發話者與收件人綁定。
- audience 擴張、外部收件人、發話者不在場。
- grant 未生效、過期、撤回。
- PersonalMemory 與 Intelligence 隔離。
- source/grant metadata 不洩漏到 NPC 台詞。
- 缺少必要身份或非時區時間時 fail closed。

## 與 051 的關係

051 的人物視角、定向關係與語域組裝仍是上游候選能力。052 是披露資格閘門，不替代 051，也不把關係強度轉成權限。後續整合順序應為：

\`051 actor perspective / relation view\`
→ \`052 disclosure qualification\`
→ \`NPC utterance assembly\`

未取得 052 ALLOW 時，不得把受限情報放進 051 的 accepted dialogue clauses；HOLD 只允許輸出不洩漏資訊存在與否的安全回應。

## 未完成／限制

- 尚未接入 1111 正式 Runtime、NPC 對話生成器或持久化 SAVE。
- 尚未執行 GitHub-hosted Runner；34/34 是本地測試，不是 CI 證據。
- 尚未完成 051→052 的整合測試。
- 尚未建立正式情報登錄／撤回介面；本輪 grant 由測試 fixture 提供。
- 不宣稱 MAIN 修改、正式部署或正式世界狀態變更。

## 治理

- 開發分支：\`node505/walkthrough-052-social-disclosure-boundaries\`
- 正式 MAIN：未修改。
- SAVE：未寫入。
- 部署：未執行。
- 新增支出：0。

**結論：** 052 核心授權判定器與 34 項本地測試通過；仍屬隔離候選，等待 Runner 與整合測試，不升格為正式 Runtime 能力。
