import tkinter as tk
from tkinter import messagebox
import sqlite3

# -------------------------------
# データベース準備（予定管理用）
# -------------------------------
conn = sqlite3.connect("schedule.db")
c = conn.cursor()
c.execute('''
CREATE TABLE IF NOT EXISTS schedule (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    title TEXT,
    time TEXT,
    memo TEXT
)
''')
conn.commit()

# -------------------------------
# メインウィンドウ設定
# -------------------------------
root = tk.Tk()
root.title("日記兼予定管理アプリ")
root.geometry("600x600")

# -------------------------------
# 日記機能
# -------------------------------
date_label = tk.Label(root, text="日付 (例: 2025-09-10)")
date_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")

date_entry = tk.Entry(root, width=20)
date_entry.grid(row=0, column=1, padx=10, pady=10, sticky="w")

content_label = tk.Label(root, text="日記内容")
content_label.grid(row=1, column=0, padx=10, pady=10, sticky="nw")

content_text = tk.Text(root, width=40, height=10)
content_text.grid(row=1, column=1, padx=10, pady=10)

def save_diary():
    date = date_entry.get()
    content = content_text.get("1.0", tk.END).strip()
    if date and content:
        filename = f"{date}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        messagebox.showinfo("保存完了", f"{filename} に保存しました。")
    else:
        messagebox.showwarning("エラー", "日付と内容を入力してください。")

save_button = tk.Button(root, text="日記保存", command=save_diary)
save_button.grid(row=2, column=1, padx=10, pady=10, sticky="e")

# -------------------------------
# 予定管理機能
# -------------------------------
schedule_date_label = tk.Label(root, text="予定日 (例: 2025-09-10)")
schedule_date_label.grid(row=3, column=0, padx=10, pady=5, sticky="w")

schedule_date_entry = tk.Entry(root, width=20)
schedule_date_entry.grid(row=3, column=1, padx=10, pady=5, sticky="w")

schedule_title_label = tk.Label(root, text="タイトル")
schedule_title_label.grid(row=4, column=0, padx=10, pady=5, sticky="w")

schedule_title_entry = tk.Entry(root, width=30)
schedule_title_entry.grid(row=4, column=1, padx=10, pady=5, sticky="w")

schedule_time_label = tk.Label(root, text="時間 (例: 14:00)")
schedule_time_label.grid(row=5, column=0, padx=10, pady=5, sticky="w")

schedule_time_entry = tk.Entry(root, width=20)
schedule_time_entry.grid(row=5, column=1, padx=10, pady=5, sticky="w")

schedule_memo_label = tk.Label(root, text="メモ")
schedule_memo_label.grid(row=6, column=0, padx=10, pady=5, sticky="nw")

schedule_memo_text = tk.Text(root, width=30, height=5)
schedule_memo_text.grid(row=6, column=1, padx=10, pady=5)

def save_schedule():
    date = schedule_date_entry.get()
    title = schedule_title_entry.get()
    time = schedule_time_entry.get()
    memo = schedule_memo_text.get("1.0", tk.END).strip()

    if date and title:
        c.execute("INSERT INTO schedule (date, title, time, memo) VALUES (?, ?, ?, ?)",
                  (date, title, time, memo))
        conn.commit()
        messagebox.showinfo("保存完了", f"{date} の予定を保存しました。")
    else:
        messagebox.showwarning("エラー", "日付とタイトルは必須です。")

schedule_save_button = tk.Button(root, text="予定保存", command=save_schedule)
schedule_save_button.grid(row=7, column=1, padx=10, pady=5, sticky="e")

# -------------------------------
# 予定一覧表示
# -------------------------------
schedule_list_label = tk.Label(root, text="予定一覧")
schedule_list_label.grid(row=8, column=0, padx=10, pady=5, sticky="w")

schedule_listbox = tk.Listbox(root, width=50, height=5)
schedule_listbox.grid(row=8, column=1, padx=10, pady=5)

def load_schedules():
    schedule_listbox.delete(0, tk.END)
    date = schedule_date_entry.get()
    c.execute("SELECT time, title FROM schedule WHERE date=?", (date,))
    for row in c.fetchall():
        schedule_listbox.insert(tk.END, f"{row[0]} {row[1]}")

load_button = tk.Button(root, text="予定読み込み", command=load_schedules)
load_button.grid(row=7, column=0, padx=10, pady=5, sticky="w")

# -------------------------------
# アプリ起動
# -------------------------------
root.mainloop()

# 終了時にDB接続を閉じる（オプション）
conn.close()
