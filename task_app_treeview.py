import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import json
import os
from datetime import datetime

SAVE_FILE = "tasks.json"

class TaskApp:
    def __init__(self, root):
        self.root = root
        self.root.title("タスクリスト - Treeview版")
        self.root.geometry("700x400")
        self.root.resizable(True, True)

        # タスクリスト
        self.tasks = []
        self.load_tasks()

        # 上部フレーム（入力エリア）
        input_frame = tk.Frame(root)
        input_frame.pack(pady=10, fill="x")

        self.task_entry = tk.Entry(input_frame, width=40)
        self.task_entry.grid(row=0, column=0, padx=5)
        self.task_entry.bind("<Return>", lambda e: self.add_task())

        self.priority_var = tk.StringVar(value="中")
        tk.OptionMenu(input_frame, self.priority_var, "高", "中", "低").grid(row=0, column=1, padx=5)

        self.deadline_entry = DateEntry(input_frame, date_pattern="yyyy-mm-dd")
        self.deadline_entry.grid(row=0, column=2, padx=5)

        tk.Button(input_frame, text="追加", command=self.add_task).grid(row=0, column=3, padx=5)

        # Treeview（タスクリスト表示）
        columns = ("task", "priority", "deadline", "done")
        self.tree = ttk.Treeview(root, columns=columns, show="headings")
        self.tree.pack(fill="both", expand=True)

        self.tree.heading("task", text="タスク内容")
        self.tree.heading("priority", text="優先度")
        self.tree.heading("deadline", text="期限")
        self.tree.heading("done", text="状態")

        self.tree.column("task", width=250)
        self.tree.column("priority", width=80, anchor="center")
        self.tree.column("deadline", width=100, anchor="center")
        self.tree.column("done", width=80, anchor="center")

        # ダブルクリックで編集
        self.tree.bind("<Double-1>", self.edit_task)

        # 下部フレーム（操作ボタン）
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=5)

        tk.Button(btn_frame, text="完了切替", command=self.toggle_done).grid(row=0, column=0, padx=5)
        tk.Button(btn_frame, text="削除", command=self.delete_task).grid(row=0, column=1, padx=5)

        self.refresh_view()

    def add_task(self):
        task_text = self.task_entry.get().strip()
        if not task_text:
            messagebox.showwarning("警告", "タスク内容を入力してください")
            return

        task = {
            "task": task_text,
            "priority": self.priority_var.get(),
            "deadline": self.deadline_entry.get(),
            "done": False
        }
        self.tasks.append(task)
        self.save_tasks()
        self.refresh_view()
        self.task_entry.delete(0, tk.END)

    def toggle_done(self):
        selected = self.tree.selection()
        if not selected:
            return
        idx = int(self.tree.index(selected[0]))
        self.tasks[idx]["done"] = not self.tasks[idx]["done"]
        self.save_tasks()
        self.refresh_view()

    def delete_task(self):
        selected = self.tree.selection()
        if not selected:
            return
        idx = int(self.tree.index(selected[0]))
        del self.tasks[idx]
        self.save_tasks()
        self.refresh_view()

    def edit_task(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        idx = int(self.tree.index(selected[0]))
        task = self.tasks[idx]

        edit_win = tk.Toplevel(self.root)
        edit_win.title("タスク編集")

        tk.Label(edit_win, text="内容:").grid(row=0, column=0, padx=5, pady=5)
        task_entry = tk.Entry(edit_win, width=40)
        task_entry.insert(0, task["task"])
        task_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(edit_win, text="優先度:").grid(row=1, column=0, padx=5, pady=5)
        priority_var = tk.StringVar(value=task["priority"])
        tk.OptionMenu(edit_win, priority_var, "高", "中", "低").grid(row=1, column=1, padx=5, pady=5)

        tk.Label(edit_win, text="期限:").grid(row=2, column=0, padx=5, pady=5)
        deadline_entry = DateEntry(edit_win, date_pattern="yyyy-mm-dd")
        deadline_entry.set_date(datetime.strptime(task["deadline"], "%Y-%m-%d"))
        deadline_entry.grid(row=2, column=1, padx=5, pady=5)

        def save_edit():
            task["task"] = task_entry.get()
            task["priority"] = priority_var.get()
            task["deadline"] = deadline_entry.get()
            self.save_tasks()
            self.refresh_view()
            edit_win.destroy()

        tk.Button(edit_win, text="保存", command=save_edit).grid(row=3, column=1, pady=10)

    def refresh_view(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        today = datetime.today().date()

        for i, task in enumerate(self.tasks):
            tags = []

            # 優先度で色分け
            if task["priority"] == "高":
                tags.append("high")
            elif task["priority"] == "中":
                tags.append("medium")
            else:
                tags.append("low")

            # 締め切りチェック
            try:
                deadline_date = datetime.strptime(task["deadline"], "%Y-%m-%d").date()
                if deadline_date <= today:
                    tags.append("overdue")
            except:
                pass

            self.tree.insert("", "end", values=(task["task"], task["priority"], task["deadline"],
                                                 "完了" if task["done"] else "未完了"), tags=tags)

        # 色スタイル設定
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


if __name__ == "__main__":
    root = tk.Tk()
    app = TaskApp(root)
    root.mainloop()
