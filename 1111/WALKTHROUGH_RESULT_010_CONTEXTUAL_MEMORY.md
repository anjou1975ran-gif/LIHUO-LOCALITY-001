# 《AI殺很大！》V0.4.0｜Walkthrough 010
# 情境式記憶檢索與注意力選擇

**日期：** 2026-12-21  
**責任節點：** NODE-505｜LH-N-060｜似伊  
**測試類型：** ISOLATED CONTEXTUAL RETRIEVAL / ACTOR OWNERSHIP / UNCERTAINTY PRESERVATION  
**狀態：** ISOLATED CANDIDATE PASS / 8 TESTS PASS / MAIN NOT MODIFIED / NOT DEPLOYED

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

## 3｜驗證結果

- GitHub Actions：[Run 50805927314](https://github.com/anjou1975ran-gif/LIHUO-LOCALITY-001/actions/runs/50805927314) — SUCCESS。
- Environment：GitHub-hosted Ubuntu 22.04／Python 3.12.16。
- compileall：PASS。
- Unit tests：8/8 PASS。
- Clean-process walkthrough：PASS。
- 情境＋目標檢索：依分數回傳 memory-business、memory-social。
- 無標籤交集的 memory-unrelated：排除。
- 跨人物私人記憶：無法進入玩家檢索結果。
- 衰退、明確遺忘及 superseded 記憶：排除。
- Rumor 保留 UNVERIFIED_RUMOR 與 uncertainty label；partial perception 保留 SUBJECTIVE_PERCEPTION。
- 檢索為唯讀操作；World Runtime version 維持 2，事件帳本未變。

首次 Runner 發現謠言測試 fixture 未先讓轉述者取得來源知識，且原測試使用未授權的接收者。依既有 relay contract 修正為 host → companion 的授權路徑；第一次失敗紀錄保留，第二次 Runner 通過。

MAIN 未修改；沒有正式 SAVE；沒有部署。

## 4｜下一步

若通過，Walkthrough 011：注意力競爭與工作記憶容量。研究多個同時出現的線索如何競爭有限注意力；角色不能同時處理全部資訊，注意力選擇需依人物目標、顯著性、緊迫度與當前社交壓力動態決定。
