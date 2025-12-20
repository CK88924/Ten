# Sum 10 Game (湊十消除)

一個基於 Python 和 Tkinter 的益智消除遊戲。目標是在網格中框選出總和為 10 的數字區域進行消除。

## 📋 環境需求 (Prerequisites)

-   **Python 3.x**
-   **Tkinter** (通常隨 Python 安裝附帶)

### ⚠️ Anaconda 使用者注意

如果您使用 Anaconda 管理 Python 環境，請確保您已切換到正確的環境後再執行程式。

```bash
# 範例：啟動您的環境 (請將 'your-env-name' 替換為您的環境名稱)
conda activate your-env-name

# 移動到專案目錄
cd /path/to/project
```

## 🚀 安裝與執行 (Installation & Usage)

1.  確保您位於專案目錄下。
2.  安裝必要的套件 (通常 Tkinter 為 Python 內建，若有缺失可嘗試以下指令):

    ```bash
    pip install tk
    ```

3.  直接執行 Python 腳本：

```bash
python sum10_game.py
```

## 🎮 玩法說明 (How to Play)

1.  **基本規則**：
    -   使用滑鼠左鍵按住並拖曳，框選一個矩形區域。
    -   如果框選區域內的數字**總和等於 10**，這些數字將被消除。
    -   目標是清除盤面上所有的數字。

2.  **時間限制**：
    -   每局遊戲限時 **5 分鐘**。

3.  **遊戲模式**：
    -   提供三種難度大小：10x16、9x15、8x14。

## 🛠️ 技能與道具 (Power-ups)

遊戲中提供三種一次性使用的輔助功能，請謹慎使用！

| 圖示/按鈕 | 功能名稱 | 描述 |
| :--- | :--- | :--- |
| **提示/解答** | **Hint** | 幫您標亮一組目前可消除的解法（黃色標示）。 |
| **打亂數字** | **Shuffle** | 將盤面上剩餘的所有數字重新隨機排列。僅在實在找不到解時使用。 |
| **消除一格** | **Eliminate** | 點擊此按鈕進入消除模式，接著點擊盤面上任意一個數字即可直接消除該數字。 |

## 📸 遊戲畫面 (Screenshots)

| 框選湊十消除 | 無解提示畫面 |
| --- | --- |
| ![](images/screenshot_select.png) | ![](images/screenshot_no_solution.png) |


## 📝 開發資訊

-   Language: Python
-   GUI Framework: Tkinter
