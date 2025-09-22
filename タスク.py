import tkinter as tk
from tkinter import ttk, messagebox, font
from tkcalendar import DateEntry
import json
import os
from datetime import datetime

SAVE_FILE = "tasks.json"

PRIORITY_ORDER = {"高": 1, "中": 2, "低": 3}

class TaskApp:
    def __init__(self, root):
        self.root = root
        self.root.title("タスクリスト - ソート＆編集強化")
        self.root.geometry("700x400")
        self.root.resizable(True, True)

        # フォント設定
        self.tree_font_size = 12
        self.tree_font = font.Font(family="Helvetica", size=self.tree_font_size)

        # タスクリスト
        self.tasks = []
        self.load_tasks()

        # 上部入力フレーム
        input_frame = tk.Frame(root)
        input_frame.pack(pady=5, fill="x")

        self.task_entry = tk.Entry(input_frame, width=40)
        self.task_entry.grid(row=0, column=0, padx=5)
        self.task_entry.bind("<Return>", lambda e: self.add_task())

        self.priority_var = tk.StringVar(value="中")
        tk.OptionMenu(input_frame, self.priority_var, "高", "中", "低").grid(row=0, column=1, padx=5)

        self.deadline_entry = DateEntry(input_frame, date_pattern="yyyy-mm-dd")
        self.deadline_entry.grid(row=0, column=2, padx=5)

        self.no_deadline_var = tk.IntVar()
        tk.Checkbutton(input_frame, text="期限なし", variable=self.no_deadline_var, command=self.toggle_deadline).grid(row=0, column=3, padx=5)

        tk.Button(input_frame, text="追加", command=self.add_task).grid(row=0, column=4, padx=5)

        # Treeview（タスクリスト表示）
        columns = ("task", "priority", "deadline")
        self.tree = ttk.Treeview(root, columns=columns, show="headings", selectmode="browse")
        self.tree.pack(fill="both", expand=True)

        style = ttk.Style()
        style.configure("Treeview", font=self.tree_font)

        for col in columns:
            self.tree.heading(col, text=col, command=lambda c=col: self.sort_by_column(c, False))

        self.tree.column("task", width=400)
        self.tree.column("priority", width=80, anchor="center")
        self.tree.column("deadline", width=100, anchor="center")

        # 同画面編集用バインド
        self.tree.bind("<Double-1>", self.on_double_click)

        # マウスホイールで文字サイズ変更
        self.tree.bind("<MouseWheel>", self.on_mouse_wheel)

        # ウィンドウリサイズで列幅調整
        self.root.bind("<Configure>", self.on_resize)

        # 下部フレーム（削除ボタン）
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=5)
        tk.Button(btn_frame, text="削除", command=self.delete_task).grid(row=0, column=0, padx=5)

        self.editing_widget = None
        self.refresh_view()

    def toggle_deadline(self):
        self.deadline_entry.config(state="disabled" if self.no_deadline_var.get() else "normal")

    def add_task(self):
        task_text = self.task_entry.get().strip()
        if not task_text:
            messagebox.showwarning("警告", "タスク内容を入力してください")
            return

        deadline = "" if self.no_deadline_var.get() else self.deadline_entry.get()
        task = {"task": task_text, "priority": self.priority_var.get(), "deadline": deadline}
        self.tasks.append(task)
        self.save_tasks()
        self.refresh_view()
        self.task_entry.delete(0, tk.END)

    def delete_task(self):
        selected = self.tree.selection()
        if not selected: return
        idx = int(self.tree.index(selected[0]))
        del self.tasks[idx]
        self.save_tasks()
        self.refresh_view()

    def on_double_click(self, event):
        region = self.tree.identify("region", event.x, event.y)
        if region != "cell": return
        row_id = self.tree.identify_row(event.y)
        column = self.tree.identify_column(event.x)
        x, y, width, height = self.tree.bbox(row_id, column)

        idx = int(self.tree.index(row_id))
        col = int(column.replace("#", "")) - 1
        col_name = self.tree['columns'][col]

        if col_name == "task":
            widget = tk.Entry(self.tree)
            widget.insert(0, self.tree.set(row_id, column))
            widget.place(x=x, y=y, width=width, height=height)
            widget.focus()
            widget.bind("<Return>", lambda e: self.finish_edit(idx, col_name, widget.get()))
            widget.bind("<FocusOut>", lambda e: widget.destroy())
            self.editing_widget = widget

        elif col_name == "priority":
            var = tk.StringVar(value=self.tree.set(row_id, column))
            widget = tk.OptionMenu(self.tree, var, "高", "中", "低", command=lambda v: self.finish_edit(idx, col_name, v))
            widget.place(x=x, y=y, width=width, height=height)
            self.editing_widget = widget

        elif col_name == "deadline":
            current = self.tree.set(row_id, column)
            widget = DateEntry(self.tree, date_pattern="yyyy-mm-dd")
            if current: widget.set_date(datetime.strptime(current, "%Y-%m-%d"))
            widget.place(x=x, y=y, width=width, height=height)
            widget.bind("<<DateEntrySelected>>", lambda e: self.finish_edit(idx, col_name, widget.get_date().strftime("%Y-%m-%d")))
            widget.bind("<FocusOut>", lambda e: widget.destroy())
            self.editing_widget = widget

    def finish_edit(self, idx, col_name, value):
        if col_name == "task" and not value.strip():
            messagebox.showwarning("警告", "タスク内容は空にできません")
            return
        self.tasks[idx][col_name] = value
        self.save_tasks()
        self.refresh_view()
        if self.editing_widget:
            self.editing_widget.destroy()
            self.editing_widget = None

    def on_mouse_wheel(self, event):
        self.tree_font_size = min(max(self.tree_font_size + (1 if event.delta>0 else -1), 8), 24)
        self.tree_font.configure(size=self.tree_font_size)

    def on_resize(self, event):
        total_width = self.tree.winfo_width()
        self.tree.column("priority", width=80)
        self.tree.column("deadline", width=100)
        self.tree.column("task", width=max(total_width-180,100))

    def refresh_view(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        today = datetime.today().date()
        for task in self.tasks:
            tags = []
            if task["priority"] == "高": tags.append("high")
            elif task["priority"] == "中": tags.append("medium")
            else: tags.append("low")
            if task["deadline"]:
                try:
                    deadline_date = datetime.strptime(task["deadline"], "%Y-%m-%d").date()
                    if deadline_date <= today: tags.append("overdue")
                except: pass
            self.tree.insert("", "end", values=(task["task"], task["priority"], task["deadline"]), tags=tags)
        self.tree.tag_configure("high", background="#ffcccc")
        self.tree.tag_configure("medium", background="#fff2cc")
        self.tree.tag_configure("low", background="#ccffcc")
        self.tree.tag_configure("overdue", foreground="red")

    def save_tasks(self):
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(self.tasks, f, ensure_ascii=False, indent=2)

    def load_tasks(self):
        if os.path.exists(SAVE_FILE):
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                self.tasks = json.load(f)

    def sort_by_column(self, col, reverse):
        if col == "priority":
            self.tasks.sort(key=lambda x: PRIORITY_ORDER.get(x[col], 99), reverse=reverse)
        elif col == "deadline":
            def date_key(x):
                try: return datetime.strptime(x[col], "%Y-%m-%d")
                except: return datetime.max
            self.tasks.sort(key=date_key, reverse=reverse)
        else:
            self.tasks.sort(key=lambda x: x[col], reverse=reverse)
        self.refresh_view()
        # 次回クリック時に昇順/降順切替
        self.tree.heading(col, command=lambda: self.sort_by_column(col, not reverse))

if __name__ == "__main__":
    root = tk.Tk()
    app = TaskApp(root)
    root.mainloop()
