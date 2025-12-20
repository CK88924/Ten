import tkinter as tk
from tkinter import messagebox
import random
import time

class Sum10Game:
    def __init__(self, root):
        self.root = root
        self.root.title("湊十消除 (Sum 10)")
        
        # Configuration
        self.CELL_SIZE = 40
        self.FONT = ("Arial", 16, "bold")
        self.BG_COLOR = "#f0f0f0"
        self.GRID_BG = "#d0d0d0"
        self.CELL_BG = "#ffffff"
        self.CELL_FG = "#333333"
        self.SELECT_OUTLINE = "#0078d7"
        # 最終提示顏色 (淺橘色)
        self.FINAL_HINT_COLOR = "#ffcc99" 
        # 單次提示顏色 (淺黃色)
        self.HINT_COLOR = "#ffff99"

        # Game State
        self.rows = 16
        self.cols = 10
        self.grid = [] 
        self.rects = {} 
        self.texts = {} 
        
        self.start_cell = None
        self.current_cell = None
        
        # Timer State
        self.time_limit = 300 # 300 seconds (5 minutes)
        self.time_left = self.time_limit
        self.timer_id = None
        
        # Hint/Shuffle State
        self.hint_used = False
        self.shuffle_used = False
        self.eliminate_used = False
        self.eliminate_mode = False
        self.hint_solution = None 
        
        # 遊戲活躍狀態，用於鎖定操作
        self.game_active = True 

        # UI Setup
        self.setup_ui()
        self.start_game(10, 16) # Default mode

    def setup_ui(self):
        # Control Panel
        control_frame = tk.Frame(self.root, pady=10)
        control_frame.pack(side=tk.TOP, fill=tk.X)
        
        # --- Mode Selection ---
        tk.Label(control_frame, text="模式選擇 (Mode):").pack(side=tk.LEFT, padx=10)
        
        modes = [
            ("10 x 16", 10, 16),
            ("9 x 15", 9, 15),
            ("8 x 14", 8, 14)
        ]

        for name, c, r in modes:
            btn = tk.Button(control_frame, text=name, command=lambda c=c, r=r: self.start_game(c, r))
            btn.pack(side=tk.LEFT, padx=5)

        # --- Additional Buttons ---
        self.hint_btn = tk.Button(control_frame, text="提示/解答 (1次)", command=self.use_hint)
        self.hint_btn.pack(side=tk.LEFT, padx=10)
        
        self.shuffle_btn = tk.Button(control_frame, text="打亂數字 (1次)", command=self.shuffle_numbers)
        self.shuffle_btn.pack(side=tk.LEFT, padx=10)

        self.eliminate_btn = tk.Button(control_frame, text="消除一格 (1次)", command=self.activate_eliminate_mode)
        self.eliminate_btn.pack(side=tk.LEFT, padx=10)
        
        tk.Button(control_frame, text="重置 (Reset)", command=self.reset_game).pack(side=tk.RIGHT, padx=10)
        
        # --- Timer Display ---
        self.timer_label = tk.Label(control_frame, text="時間: 05:00", font=("Arial", 14), fg="red")
        self.timer_label.pack(side=tk.RIGHT, padx=10)

        # Canvas for Grid
        self.canvas_frame = tk.Frame(self.root, bg=self.BG_COLOR, padx=20, pady=20)
        self.canvas_frame.pack(fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(self.canvas_frame, bg=self.GRID_BG, highlightthickness=0)
        self.canvas.pack()

        # Event Bindings 
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)

    def start_game(self, cols, rows):
        self.cols = cols
        self.rows = rows
        self.reset_game()

    def reset_game(self):
        # Stop existing timer
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            
        # Reset Game State
        self.hint_used = False
        self.shuffle_used = False
        self.eliminate_used = False
        self.eliminate_mode = False
        self.hint_solution = None
        self.game_active = True 
        
        self.time_left = self.time_limit
        
        self.hint_btn.config(state=tk.NORMAL)
        self.shuffle_btn.config(state=tk.NORMAL)
        self.eliminate_btn.config(state=tk.NORMAL, bg="SystemButtonFace")
        
        # Generate numbers
        self.grid = [[random.randint(1, 9) for _ in range(self.cols)] for _ in range(self.rows)]
        
        # Resize canvas
        width = self.cols * self.CELL_SIZE
        height = self.rows * self.CELL_SIZE
        self.canvas.config(width=width, height=height)
        
        self.draw_grid()
        self.start_timer()

    # --- Timer Methods ---

    def start_timer(self):
        self.update_timer()
        self.timer_id = self.root.after(1000, self.countdown)

    def countdown(self):
        self.time_left -= 1
        self.update_timer()
        
        if self.time_left <= 0:
            self.game_over("時間到！遊戲結束！")
        else:
            self.timer_id = self.root.after(1000, self.countdown)

    def update_timer(self):
        minutes = self.time_left // 60
        seconds = self.time_left % 60
        time_str = f"時間: {minutes:02d}:{seconds:02d}"
        self.timer_label.config(text=time_str)

    def game_over(self, message):
        if self.timer_id:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        
        # 停止遊戲互動
        self.game_active = False 
        
        self.hint_btn.config(state=tk.DISABLED)
        self.shuffle_btn.config(state=tk.DISABLED)
        self.eliminate_btn.config(state=tk.DISABLED)

        # 檢查所有剩餘的解 (僅在時間到或盤面無解時觸發)
        if message.startswith("時間到") or message.startswith("盤面無解"):
            # 使用新的擴展檢查，以找到所有可能的矩形解
            remaining_solutions = self.check_solvable_by_rectangle(return_all=True)
            
            if remaining_solutions:
                # 合併所有解法的座標
                all_coords_to_highlight = set()
                for solution in remaining_solutions:
                    for coord in solution:
                        all_coords_to_highlight.add(coord)
                        
                self.hint_solution = list(all_coords_to_highlight) 
                self.draw_grid(final_hint=True) 
                
                # 更新訊息
                if message.startswith("時間到"):
                    message += f"\n您錯過了 {len(remaining_solutions)} 組解法 (已標亮)！"
                elif message.startswith("盤面無解"):
                    message = f"盤面無簡單相鄰湊十解，但發現 {len(remaining_solutions)} 組矩形解法 (已標亮)。遊戲結束！"
                
            elif message.startswith("時間到"):
                 message += "\n目前盤面已無任何矩形湊十解法。"
            elif message.startswith("盤面無解"):
                message = "盤面已無任何矩形湊十解法。遊戲結束！"

        messagebox.showinfo("遊戲結束", message)

    # --- Drawing and Interaction Methods ---

    def draw_grid(self, final_hint=False): 
        self.canvas.delete("all")
        self.rects = {}
        self.texts = {}

        for r in range(self.rows):
            for c in range(self.cols):
                x1 = c * self.CELL_SIZE
                y1 = r * self.CELL_SIZE
                x2 = x1 + self.CELL_SIZE
                y2 = y1 + self.CELL_SIZE

                val = self.grid[r][c]
                
                # Determine background color
                bg_color = self.CELL_BG if val is not None else self.GRID_BG
                
                # Apply highlight color
                if self.hint_solution and (r, c) in self.hint_solution:
                    # final_hint 用淺橘色，單次提示用淺黃色
                    bg_color = self.FINAL_HINT_COLOR if final_hint else self.HINT_COLOR
                
                rect_id = self.canvas.create_rectangle(
                    x1, y1, x2, y2, 
                    fill=bg_color, 
                    outline="#aaaaaa",
                    tags="grid_cell"
                )
                self.rects[(r, c)] = rect_id

                # Draw number
                if val is not None:
                    text_id = self.canvas.create_text(
                        (x1 + x2) / 2, (y1 + y2) / 2,
                        text=str(val),
                        font=self.FONT,
                        fill=self.CELL_FG
                    )
                    self.texts[(r, c)] = text_id
        # Redraw selection box on top if it exists
        self.update_selection_visual()

    def get_cell_coords(self, x, y):
        c = int(x / self.CELL_SIZE)
        r = int(y / self.CELL_SIZE)
        # Clamp
        c = max(0, min(self.cols - 1, c))
        r = max(0, min(self.rows - 1, r))
        return r, c

    def on_press(self, event):
        if not self.game_active: 
            return
        r, c = self.get_cell_coords(event.x, event.y)
        
        # 處理消除模式
        if self.eliminate_mode:
            if 0 <= r < self.rows and 0 <= c < self.cols and self.grid[r][c] is not None:
                self.eliminate([(r, c)])
                self.eliminate_used = True
                self.eliminate_mode = False
                self.eliminate_btn.config(state=tk.DISABLED, bg="SystemButtonFace")
                self.canvas.config(cursor="")
                self.check_game_over()
                # 檢查消除後是否導致無解 (雖然消除通常是好事，但以防萬一)
                if not self.check_solvable_by_rectangle(return_all=False):
                    self.game_over("盤面無解，遊戲結束！")
            return

        if 0 <= r < self.rows and 0 <= c < self.cols and self.grid[r][c] is not None:
            self.start_cell = (r, c)
            self.current_cell = (r, c)
            self.update_selection_visual()

    def on_drag(self, event):
        if not self.game_active: 
            return
        r, c = self.get_cell_coords(event.x, event.y)
        if self.start_cell and (r, c) != self.current_cell:
            self.current_cell = (r, c)
            self.update_selection_visual()

    def on_release(self, event):
        if not self.game_active: 
            return
        if self.start_cell and self.current_cell:
            self.process_selection()
        
        self.start_cell = None
        self.current_cell = None
        self.canvas.delete("selection")
        # 清除提示視覺效果
        self.hint_solution = None
        self.draw_grid() 

    def update_selection_visual(self):
        self.canvas.delete("selection")
        if not self.start_cell or not self.current_cell:
            return

        r1, c1 = self.start_cell
        r2, c2 = self.current_cell
        
        row_start, row_end = sorted((r1, r2))
        col_start, col_end = sorted((c1, c2))

        x1 = col_start * self.CELL_SIZE
        y1 = row_start * self.CELL_SIZE
        x2 = (col_end + 1) * self.CELL_SIZE
        y2 = (row_end + 1) * self.CELL_SIZE

        # Draw selection box
        self.canvas.create_rectangle(
            x1, y1, x2, y2,
            outline=self.SELECT_OUTLINE,
            width=3,
            tags="selection"
        )

    def process_selection(self):
        r1, c1 = self.start_cell
        r2, c2 = self.current_cell
        
        row_start, row_end = sorted((r1, r2))
        col_start, col_end = sorted((c1, c2))

        selected_values = []
        selected_coords = []

        for r in range(row_start, row_end + 1):
            for c in range(col_start, col_end + 1):
                val = self.grid[r][c]
                if val is not None:
                    selected_values.append(val)
                    selected_coords.append((r, c))

        if not selected_values:
            return

        total_sum = sum(selected_values)

        if total_sum == 10:
            self.eliminate(selected_coords)
            self.check_game_over() 
            
            # 使用新的擴展檢查來判斷是否真的無解
            if not self.check_solvable_by_rectangle(return_all=False):
                 self.game_over("盤面無解，遊戲結束！") 
        else:
            pass

    def eliminate(self, coords):
        for r, c in coords:
            self.grid[r][c] = None
            # Update visual
            self.canvas.itemconfig(self.rects[(r, c)], fill=self.GRID_BG)
            if (r, c) in self.texts:
                self.canvas.delete(self.texts[(r, c)])
                del self.texts[(r, c)]

    
    # --- Hint/Shuffle and Solvability Check Methods ---
    
    def check_solvable_by_rectangle(self, return_all=False):
        """
        檢查盤面上所有可能的矩形選取區域 (包括單個、水平、垂直、2x2等) 
        是否存在和為 10 的組合。
        :param return_all: True 返回所有解法列表，False 只返回 True/False (用於快速檢查)
        """
        all_solutions = []

        for r1 in range(self.rows):
            for c1 in range(self.cols):
                # 遍歷右下角的終點 (r2, c2)
                for r2 in range(r1, self.rows):
                    for c2 in range(c1, self.cols):
                        
                        # 跳過單個空白格
                        if r1 == r2 and c1 == c2 and self.grid[r1][c1] is None:
                            continue

                        current_sum = 0
                        current_coords = []
                        valid_selection = False # 至少包含一個數字

                        # 計算矩形區域 [r1:r2] x [c1:c2] 的總和
                        for r in range(r1, r2 + 1):
                            for c in range(c1, c2 + 1):
                                val = self.grid[r][c]
                                if val is not None:
                                    current_sum += val
                                    current_coords.append((r, c))
                                    valid_selection = True
                        
                        # 檢查是否為解
                        if valid_selection and current_sum == 10:
                            if return_all:
                                all_solutions.append(current_coords)
                            else:
                                return True # 找到第一個解即返回 True
        
        if return_all:
            # 必須去重，因為相同的組合可能被不同的 r1, c1/r2, c2 定義
            unique_solutions = []
            seen_sets = set()
            for sol in all_solutions:
                sol_tuple = tuple(sorted(sol))
                if sol_tuple not in seen_sets:
                    unique_solutions.append(sol)
                    seen_sets.add(sol_tuple)
            return unique_solutions
        
        return False # 未找到任何解法


    def use_hint(self):
        if not self.game_active: 
            return
        if self.hint_used:
            messagebox.showinfo("提示", "提示/解答功能只能使用一次。")
            return

        self.hint_used = True
        self.hint_btn.config(state=tk.DISABLED)

        # 提示功能需要找所有解中的第一個
        solution_list = self.check_solvable_by_rectangle(return_all=True)
        solution_coords = solution_list[0] if solution_list else None

        if solution_coords:
            self.hint_solution = solution_coords
            self.draw_grid(final_hint=False) 
            messagebox.showinfo("提示", f"找到一組和為10的數字！ (已標亮)")
        else:
            # 如果提示找不到解，則視為當前盤面無解，直接結束遊戲
            self.game_over("盤面無解，遊戲結束！") 

    def shuffle_numbers(self):
        if not self.game_active: 
            return
        if self.shuffle_used:
            messagebox.showinfo("打亂", "打亂數字功能只能使用一次。")
            return

        self.shuffle_used = True
        self.shuffle_btn.config(state=tk.DISABLED)

        remaining_numbers = []
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] is not None:
                    remaining_numbers.append(self.grid[r][c])

        if not remaining_numbers:
            messagebox.showinfo("打亂", "沒有數字可供打亂！")
            return

        random.shuffle(remaining_numbers)
        
        # 重新分配數字
        idx = 0
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] is not None:
                    self.grid[r][c] = remaining_numbers[idx]
                    idx += 1
        
        self.draw_grid()
        # 打亂後，檢查是否有解，防止打亂出一個無解盤面
        if not self.check_solvable_by_rectangle(return_all=False):
             self.game_over("盤面無解，遊戲結束！")


    def activate_eliminate_mode(self):
        if not self.game_active:
            return
        if self.eliminate_used:
            messagebox.showinfo("消除", "消除一格功能只能使用一次。")
            return
            
        if self.eliminate_mode:
            # Toggle off if already on
            self.eliminate_mode = False
            self.eliminate_btn.config(bg="SystemButtonFace")
            self.canvas.config(cursor="")
        else:
            self.eliminate_mode = True
            self.eliminate_btn.config(bg="#ff9999") # Highlight button
            self.canvas.config(cursor="crosshair") # Change cursor
            messagebox.showinfo("消除模式", "請點擊盤面上的一個數字將其消除。")


    # --- Game Over Check ---

    def check_game_over(self):
        all_cleared = True
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] is not None:
                    all_cleared = False
                    break
            if not all_cleared:
                break
                
        if all_cleared:
            self.game_over("恭喜！您成功清除了所有數字！")
            return True
            
        return False

if __name__ == "__main__":
    root = tk.Tk()
    app = Sum10Game(root)
    root.mainloop()