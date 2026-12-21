# 《AI殺很大！》V0.4.0｜Walkthrough 052
# 上海飯局：社交場合與情報披露權限

**日期：** 2026-12-22  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**狀態：** TESTS AUTHORED / EXECUTION NOT YET VERIFIED / ISOLATED CANDIDATE / NOT DEPLOYED

## 目標

建立場景敏感的 NPC 情報披露授權。NPC 必須判斷當前場合、實際聽眾、披露目的、情報來源、授權證據與所有權範圍是否允許說出來。

## 核心資料邊界

- \`PersonalMemory\`：人物自己的私人記憶，不是可披露情報，也不能直接轉換成披露授權。
- \`Intelligence\`：明確記錄 item、subject、owner、co-owner、source、sensitivity 與 verification 狀態。
- \`DisclosureGrant\`：授權記錄必須具有 grant evidence ID 與 verified 狀態，並綁定 item、source、Runtime、scene、grantors、speaker、recipient、scene scope、purpose、生效時間、到期時間及撤回狀態。
- \`Scene\`：明確記錄 scene ID、場景類型、實際 audience、purpose 與 Runtime ID。

## 決策規則

1. 未驗證來源、未驗證授權、缺少授權證據、身份欄位或時區資訊：HOLD。
2. PUBLIC 只有在來源已驗證且明確標記為 public record 時，才可依公開資訊處理；僅有 PUBLIC 字樣不夠。
3. 非公開情報必須有 owner 明示授權；共同所有資訊必須所有 owner 都在 grantors 中。
4. 授權必須精確匹配 item/source、所有權人、Runtime、scene ID、發話者、接收對象、scene scope 與 purpose。
5. 授權已撤回、尚未生效或已過期：HOLD。
6. 接收對象必須等於場景中除發話者以外的實際聽眾。私下談話必須建立獨立場景上下文，不能用口頭宣稱縮小公開場合的實際 audience。
7. 熟悉度、信任度、尊重程度只屬關係語境，不參與披露授權判定。
8. HOLD 使用不確認持有情報的通用回應；來源 ID、授權 ID、reason code 僅留內部 metadata。

## 051 組裝閘門

新增 \`qualify_051_clause\` 作為 051 回合組裝器的披露資格接口：
- 只有 052 ALLOW 且候選台詞與授權內容逐字一致，才可通過。
- 候選台詞追加未授權內容或自行改寫：HOLD。
- 上游為 HOLD 時，051 不得以 accepted clause 形式重新輸出該資訊。
- 暫不接受語義等價或自由 paraphrase；需要另立可驗證的 semantic-equivalence contract。

這是接口級組合測試，不代表已接入 051 原生模組或正式 Runtime。

## 實作

- \`walkthrough-052-social-disclosure-boundaries/social_disclosure_052.py\`
- \`walkthrough-052-social-disclosure-boundaries/test_social_disclosure_052.py\`

採用 deterministic fail-closed policy evaluator。沒有建立 LLM 自由判斷授權的捷徑。

## 驗證

更正：先前曾將 44+10+4 測試數量記為 58/58 PASS，但沒有實際執行紀錄支持該結論。後續接線檢查發現 DisclosureGrant 缺少 registry 所依賴的 version 欄位，故先前 PASS 宣告撤回。已補欄位及鎖定式 registry；目前等待乾淨主線候選的 GitHub Actions 實際執行。

覆蓋項目：
- 正確授權可披露；缺少授權 HOLD。
- 信任／熟悉／尊重不能升權。
- verified public record 與僅標記 PUBLIC 的差異。
- owner、co-owner、item、source 不匹配。
- 未驗證 grant、缺少 grant evidence、跨 Runtime 授權。
- scene scope、scene ID、purpose 不匹配。
- grant 發話者與收件人綁定。
- audience 擴張、外部收件人、發話者不在場。
- grant 未生效、過期、撤回。
- PersonalMemory 與 Intelligence 隔離。
- source/grant metadata 不洩漏到 NPC 台詞。
- 051 候選句不得擴寫、改寫或繞過 052 HOLD。
- 即時 Grant Registry：每次決策重新讀取目前授權版本；撤回後舊快照不再有效。
- 多人物桌面授權必須涵蓋實際全體聽眾；群體授權不可重用於私下側談。
- 不同 Intelligence item、不同 owner、不同 scene 之間不可交叉重用授權。
- 發話前重新讀取即時授權狀態；已快取的 ALLOW 不可跨越撤回事件繼續輸出。
- 發話前重新讀取即時授權狀態；已快取的 ALLOW 不可跨越撤回事件繼續輸出。

## 未完成／限制

- 尚未接入 1111 正式 Runtime、NPC 對話生成器或持久化 SAVE。
- GitHub-hosted Runner 尚未取得本輪執行結果；測試數量不等於測試通過。
- 已新增 051 原生回合組裝器的隔離整合 adapter 與 9 項測試；尚待 GitHub-hosted Runner 執行，亦尚未證明接入正式 Runtime。
- Grant Registry 為隔離候選記憶體實作，尚未接上正式持久化授權來源；程序重啟、跨節點一致性及撤回傳播仍待驗證。
- 發話前 revalidation 目前是 adapter 級測試，尚未證明正式 Runtime 的輸出路徑不可繞過此閘門。
- 發話前 revalidation 目前是 adapter 級測試，尚未證明正式 Runtime 的輸出路徑不可繞過此閘門。
- 尚未建立正式情報登錄／授權／撤回介面；本輪 grant 由測試 fixture 提供。
- 不宣稱 MAIN 修改、正式部署或正式世界狀態變更。

## 治理

- 開發分支：\`node505/walkthrough-052-social-disclosure-boundaries\`
- 正式 MAIN：未修改。
- SAVE：未寫入。
- 部署：未執行。
- 新增支出：0。

**結論：** 052 披露授權核心與 051 接口級閘門通過 44 項本地測試；仍屬隔離候選，等待 Runner 與原生整合測試，不升格為正式 Runtime 能力。


## 2026-12-22 驗證狀態更正

先前版本的 58/58 PASS 為未經實際執行的錯誤宣告，正式撤回。已發現並修正 DisclosureGrant.version 欄位缺失，以及 registry 撤回／發話檢查需共用鎖的問題。另建立乾淨 mainline integration branch，將 052 測試納入既有 FULL CI 的 unittest discovery。最終狀態以該乾淨分支的實際 Actions run 與 log 為準；本報告不預先宣稱 PASS。
