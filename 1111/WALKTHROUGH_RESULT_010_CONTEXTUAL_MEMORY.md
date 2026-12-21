# 《AI殺很大！》V0.4.0｜Walkthrough 010
# 情境式記憶檢索與注意力選擇

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED CONTEXTUAL RETRIEVAL / ACTOR OWNERSHIP / UNCERTAINTY PRESERVATION  
**狀態：** CANDIDATE IMPLEMENTED / AWAITING RUNNER / MAIN NOT MODIFIED / NOT DEPLOYED

## 1｜結構決定

人物進入場景時，不應把全部長期記憶灌入語義模型。應由場景上下文與人物當前目標，從該人物自己的可提取記憶中選擇有限候選。

檢索結果不是世界真相清單。必須保留來源型態及不確定性：
- KNOWN_FACT：人物已知的事實。
- SUBJECTIVE_PERCEPTION：人物自己的觀察或主觀感受。
- UNVERIFIED_RUMOR：人物收到的未驗證轉述。

無情境或目標關聯的記憶，即使強度高、重要性高，也不得被選入。

## 2｜實作

擴充 `character_memory.py`：
- MemoryEntry 新增 tags、importance、uncertainty_label。
- MemoryRetrievalQuery 提供 actor、scene、context tags、goal tags、結果上限及最低分數。
- 檢索只讀取該 actor 的記憶，排除衰退、遺忘及已被修正的版本。
- 相關性分數採透明固定權重：情境標籤 40%、目標標籤 30%、記憶強度 20%、重要性 10%。
- 無任何情境或目標標籤交集的記憶永不回傳。
- 結果保留 matched tags、來源型態及 uncertainty label。
- 同分時以重要性、時間與 ID 作穩定排序。
- 檢索不修改記憶或 World Runtime。

## 3｜驗證狀態

Runner 尚未完成前不宣稱 PASS。預定驗證：
- compileall；
- 8 個單元測試；
- clean-process walkthrough；
- 情境與目標排序、無關記憶排除、跨人物隔離、衰退／遺忘／修正排除、不確定性保留、唯讀性。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

若通過，Walkthrough 011：注意力競爭與工作記憶容量。研究多個同時出現的線索如何競爭有限注意力；角色不能同時處理全部資訊，注意力選擇需依人物目標、顯著性、緊迫度與當前社交壓力動態決定。
