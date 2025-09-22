from flask import Flask, render_template, request, redirect, url_for
import datetime

app = Flask(__name__)

# メモリ上にタスクを保持（簡易版）
tasks = []

# 優先度の順序を定義
priority_order = {"高": 3, "中": 2, "低": 1}


@app.route("/")
def index():
    sort_by = request.args.get("sort", "deadline")  # デフォルトは期限順

    # ソート処理
    if sort_by == "deadline":
        sorted_tasks = sorted(tasks, key=lambda t: t["deadline"] or datetime.date.max)
    elif sort_by == "priority":
        sorted_tasks = sorted(tasks, key=lambda t: priority_order.get(t["priority"], 0), reverse=True)
    else:
        sorted_tasks = tasks

    return render_template("index.html", tasks=sorted_tasks)


@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title")
    deadline = request.form.get("deadline")
    priority = request.form.get("priority")

    task = {
        "title": title,
        "deadline": datetime.datetime.strptime(deadline, "%Y-%m-%d").date() if deadline else None,
        "priority": priority,
    }
    tasks.append(task)
    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>")
def delete_task(task_id):
    if 0 <= task_id < len(tasks):
        tasks.pop(task_id)
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

