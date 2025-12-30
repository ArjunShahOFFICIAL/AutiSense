from flask import Flask, render_template
from database import get_logs, get_summary

app = Flask(__name__)

@app.route("/")
def dashboard():
    logs = get_logs()
    summary = get_summary()
    print("LOGS:", logs)
    print("SUMMARY:", summary)
    return render_template("dashboard.html", logs=logs, summary=summary)

if __name__ == "__main__":
    app.run(debug=True)