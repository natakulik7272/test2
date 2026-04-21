from flask import Flask, render_template, request, jsonify
import json, csv, time

app = Flask(__name__)

ADMIN_PASSWORD = "1234"

def load_questions():
    with open("questions.json", "r", encoding="utf-8") as f:
        return json.load(f)

def save_questions(data):
    with open("questions.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

@app.route("/")
def test_page():
    return render_template("test.html")

@app.route("/admin")
def admin_page():
    return render_template("admin.html")

@app.route("/questions")
def questions():
    data = load_questions()

    # прибираємо правильні відповіді
    safe = []
    for q in data:
        safe_q = {
            "id": q["id"],
            "question": q["question"],
            "answers": [{"text": a["text"]} for a in q["answers"]]
        }
        safe.append(safe_q)

    return jsonify(safe)

@app.route("/submit", methods=["POST"])
def submit():
    user = request.json
    data = load_questions()

    score = 0

    for q in data:
        correct = [i for i,a in enumerate(q["answers"]) if a["correct"]]
        user_ans = user["answers"].get(str(q["id"]), [])

        if sorted(correct) == sorted(user_ans):
            score += 1

    # зберігаємо результат
    with open("results.csv", "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([time.strftime("%Y-%m-%d %H:%M"), user["name"], score, len(data)])

    return jsonify({"score": score, "total": len(data)})

@app.route("/add", methods=["POST"])
def add():
    data = request.json

    if data.get("password") != ADMIN_PASSWORD:
        return "Forbidden", 403

    questions = load_questions()
    questions.append(data["question"])
    save_questions(questions)

    return "OK"

if __name__ == "__main__":
    app.run()