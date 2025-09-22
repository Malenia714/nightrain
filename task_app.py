"""
Tkinter タスクリストアプリ（保存・読み込み + Enterで追加）
ファイル名: task_app_with_save.py

変更点:
- tasks.json に自動保存 / 読み込み
- Entry に Enter をバインドして Enter で追加可能
- 保存 / 名前を付けて保存 / 読み込み ボタンを追加
- 追加・削除・完了切替・並び替えのたびに自動保存
- ウィンドウはリサイズ可能

次のステップ: Treeview に置き換えて色分け・期限追加・編集機能を実装します。
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os

# 保存ファイル名（同ディレクトリに作成されます）
FILE_NAME = "tasks.json"

# タスクを保持するリスト（各要素は dict: text, priority, completed）
tasks = []

# 優先度順（ソート時に参照）
PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}

# -------- ファイル入出力関連 --------

def load_tasks_from_file(path=FILE_NAME):
    """指定した JSON ファイルから tasks を読み込む（存在しなければ何もしない）。"""
    global tasks
    if not os.path.exists(path):
        return
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            # 読み込んだデータが期待フォーマット（リスト）か確認
            if isinstance(data, list):
                tasks = data
            else:
                messagebox.showwarning("読み込み警告", "ファイルの形式が正しくありません。リストを期待しています。")
    except Exception as e:
        messagebox.showerror("読み込みエラー", f"ファイルの読み込みに失敗しました:\n{e}")


def save_tasks_to_file(path=FILE_NAME):
    """現在の tasks を指定ファイルに JSON として保存する。"""
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(tasks, f, ensure_ascii=False, indent=2)
    except Exception as e:
        messagebox.showerror("保存エラー", f"ファイルの保存に失敗しました:\n{e}")


# -------- タスク操作関連 --------

def add_task(event=None):
    """入力欄の内容を新しいタスクとして追加（Enter キーやボタンから呼ばれる）。"""
    text = entry_task.get().strip()
    priority = combo_priority.get()
    if not text:
        messagebox.showwarning("警告", "タスクを入力してください")
        return

    task = {"text": text, "priority": priority, "completed": False}
    tasks.append(task)

    # UI をクリアして再描画
    entry_task.delete(0, tk.END)
    combo_priority.set("Medium")
    refresh_list()

    # 追加したら自動保存
    save_tasks_to_file()


def toggle_complete(event=None):
    """選択中のタスクの完了フラグをトグル（ダブルクリックで呼ばれる）。"""
    sel = listbox_tasks.curselection()
    if not sel:
        return
    idx = sel[0]
    tasks[idx]["completed"] = not tasks[idx].get("completed", False)
    refresh_list()
    save_tasks_to_file()


def delete_task():
    """選択中のタスクを削除する（削除ボタンで呼ばれる）。"""
    sel = listbox_tasks.curselection()
    if not sel:
        messagebox.showinfo("情報", "削除するタスクを選択してください")
        return
    idx = sel[0]
    del tasks[idx]
    refresh_list()
    save_tasks_to_file()


def sort_tasks():
    """現在選択されているソートモードに応じて tasks を並び替える。"""
    mode = combo_sort.get()
    if mode == "優先度（高→低）":
        tasks.sort(key=lambda t: PRIORITY_ORDER.get(t.get("priority", "Medium")))
    elif mode == "優先度（低→高）":
        tasks.sort(key=lambda t: PRIORITY_ORDER.get(t.get("priority", "Medium")), reverse=True)
    elif mode == "未完了優先":
        tasks.sort(key=lambda t: t.get("completed", False))
    refresh_list()
    save_tasks_to_file()


# -------- UI 更新 --------

def refresh_list():
    """Listbox の中身を tasks に合わせて書き換える（表示用のヘルパー）。"""
    listbox_tasks.delete(0, tk.END)
    for t in tasks:
        text = t.get("text", "")
        if t.get("completed"):
            text = f"[完了] {text}"
        listbox_tasks.insert(tk.END, f"{text} （{t.get('priority', 'Medium')}）")


# -------- ファイルダイアログラッパー（ユーザーによる別名保存・読み込み） --------

def load_from_dialog():
    """ユーザーにファイル選択ダイアログを表示して読み込みを行う。"""
    path = filedialog.askopenfilename(defaultextension=".json", filetypes=[("JSON", "*.json"), ("All files", "*")])
    if not path:
        return
    load_tasks_from_file(path)
    refresh_list()


def save_as_dialog():
    """ユーザーに保存先を選ばせて保存する（名前を付けて保存）。"""
    path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json"), ("All files", "*")])
    if not path:
        return
    save_tasks_to_file(path)


# -------- アプリ本体（ウィンドウとウィジェットの生成） --------

root = tk.Tk()                            # メインウィンドウを作成
root.title("タスクリスト")               # ウィンドウタイトルを設定
root.geometry("480x480")                # 初期サイズを指定
root.resizable(True, True)                # 横・縦ともリサイズを許可

# 入力部分のフレームを作成
frame_input = tk.Frame(root)
frame_input.pack(pady=10)

# タスク入力用の Entry（ここで Enter をバインド）
entry_task = tk.Entry(frame_input, width=30)
entry_task.pack(side=tk.LEFT, padx=5)
entry_task.bind("<Return>", add_task)   # Enter キーで add_task を呼ぶ

# 優先度選択用の Combobox
combo_priority = ttk.Combobox(frame_input, values=["High", "Medium", "Low"], width=8)
combo_priority.set("Medium")
combo_priority.pack(side=tk.LEFT, padx=5)

# 追加ボタン（クリックで追加）
btn_add = tk.Button(frame_input, text="追加", command=add_task)
btn_add.pack(side=tk.LEFT, padx=5)

# 並び替えコントロール
frame_sort = tk.Frame(root)
frame_sort.pack(pady=5)

combo_sort = ttk.Combobox(frame_sort, values=["優先度（高→低）", "優先度（低→高）", "未完了優先"], width=20)
combo_sort.set("優先度（高→低）")
combo_sort.pack(side=tk.LEFT, padx=5)

btn_sort = tk.Button(frame_sort, text="並び替え", command=sort_tasks)
btn_sort.pack(side=tk.LEFT, padx=5)

# 保存・読み込みボタン
frame_buttons = tk.Frame(root)
frame_buttons.pack(pady=5)

btn_save = tk.Button(frame_buttons, text="保存", command=save_tasks_to_file)
btn_save.pack(side=tk.LEFT, padx=5)

btn_save_as = tk.Button(frame_buttons, text="名前を付けて保存", command=save_as_dialog)
btn_save_as.pack(side=tk.LEFT, padx=5)

btn_load = tk.Button(frame_buttons, text="読み込み", command=load_from_dialog)
btn_load.pack(side=tk.LEFT, padx=5)

# タスクリストを表示する Listbox
listbox_tasks = tk.Listbox(root, width=70, height=15)
listbox_tasks.pack(pady=10)
listbox_tasks.bind("<Double-1>", toggle_complete)   # ダブルクリックで完了切替

# 削除ボタン
btn_delete = tk.Button(root, text="選択したタスクを削除", command=delete_task)
btn_delete.pack(pady=5)

# アプリ起動時に保存ファイルがあれば自動読み込みして表示
load_tasks_from_file()
refresh_list()

# ウィンドウ閉じる時に自動保存してから終了
def on_closing():
    save_tasks_to_file()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_closing)

# メインループ開始（ここで GUI が表示され操作可能になる）
root.mainloop()
