
from flask import Flask, render_template, request, session, redirect, url_for
from flask import Flask, render_template, request, session, redirect, url_for
import re

app = Flask(__name__)
app.secret_key = "briefready-development-key"


def analyze_request(text):
    lower_text = text.lower()

    confirmed = []
    suggestions = []
    unclear = []
    missing = []
    questions = []
    evidence = []

    known_features = [
        "shopping website",
        "contact form",
        "login",
        "search",
        "shopping cart",
        "checkout",
        "dashboard",
        "blog",
        "video lessons",
        "online learning website"
    ]

    for feature in known_features:
        match = re.search(re.escape(feature), text, re.IGNORECASE)

        if match:
            confirmed.append(match.group())

            start = max(0, text.rfind(".", 0, match.start()) + 1)
            end = text.find(".", match.end())

            if end == -1:
                end = len(text)

            original_sentence = text[start:end].strip()

            evidence.append({
                "phrase": match.group(),
                "original_text": original_sentence
    })
    conflicts = []

    conflict_pairs = [
        ("offline", "online"),
        ("no login", "login required"),
        ("free", "paid"),
        ("no payment", "payment required")
    ]

    for first, second in conflict_pairs:
        if first in lower_text and second in lower_text:
            conflicts.append(
                "Possible conflict between '" + first +
                "' and '" + second +
                "'. Please clarify with the client."
            )
    vague_words = [
        "modern", "quickly", "asap",
        "simple", "attractive",
        "professional", "user-friendly",
        "complete"
    ]

    for word in vague_words:
        match = re.search(r"\b" + re.escape(word) + r"\b",
                          text, re.IGNORECASE)
        if match:
            unclear.append(match.group())

    if "page" not in lower_text:
        missing.append("Number of pages")

    if "content" not in lower_text:
        missing.append("Who will provide the website content?")

    deadline_words = [
        "deadline", "tomorrow", "by monday",
        "by friday", "by tomorrow"
    ]

    if not any(word in lower_text for word in deadline_words):
        missing.append("Exact project deadline")

    if "shopping" in lower_text or "e-commerce" in lower_text:
        if "payment" not in lower_text:
            missing.append("Payment method")
    if unclear:
        for item in unclear:
            suggestions.append(
                "Suggested interpretation of '" + item +
                "' needs client approval."
            )
    for item in missing:
        questions.append("Could you clarify: " + item + "?")

    for item in unclear:
        questions.append(
            "What exactly do you mean by '" + item + "'?"
        )

    brief = "PROJECT BRIEF\n\n"
    brief += "Confirmed requirements:\n"

    if confirmed:
        for item in confirmed:
            brief += "- " + item + "\n"
    else:
        brief += "- No confirmed features detected yet.\n"

    brief += "\nUnresolved decisions:\n"

    for item in missing + unclear:
        brief += "- To be confirmed: " + item + "\n"

    if not missing and not unclear:
        brief += "- None detected by basic checks.\n"
    decisions = []

    for item in missing + unclear:
        decisions.append({
            "requirement": item,
            "status": "Not Asked"
        })
    total_items = len(confirmed) + len(missing) + len(unclear)

    if total_items > 0:
        readiness_score = round(
            (len(confirmed) / total_items) * 100
        )
    else:
        readiness_score = 0

    if readiness_score >= 80:
        readiness_label = "Almost Ready"
    elif readiness_score >= 50:
        readiness_label = "Needs Review"
    else:
        readiness_label = "Not Ready"

    return {
        "readiness_score": readiness_score,
        "readiness_label": readiness_label,
        "confirmed": confirmed,
        "suggestions": suggestions,
        "decisions": decisions,
        "unclear": unclear,
        "missing": missing,
        "questions": questions,
        "brief": brief,
        "deliverables": confirmed,
        "evidence": evidence,
        "conflicts": conflicts
    }
@app.route("/update_status", methods=["POST"])
def update_status():
    requirement = request.form.get("requirement")
    status = request.form.get("status")

    allowed_statuses = [
        "Not Asked",
        "Awaiting Answer",
        "Confirmed",
        "Needs Clarification"
    ]

    if status in allowed_statuses and requirement:
        statuses = session.get("statuses", {})
        statuses[requirement] = status
        session["statuses"] = statuses

    return redirect(url_for("home") + "#decision-tracker")
@app.route("/", methods=["GET", "POST"])
def home():
    result = None

    if request.method == "POST":
        request_text = request.form.get(
            "project_request", ""
        ).strip()

        session["project_request"] = request_text

    else:
        request_text = session.get(
            "project_request", ""
        )

    if request_text:
        result = analyze_request(request_text)

        for decision in result["decisions"]:
            decision["status"] = session.get(
                "statuses", {}
            ).get(
                decision["requirement"],
                decision["status"]
            )

    return render_template(
        "index.html",
        result=result,
        request_text=request_text
    )


if __name__ == "__main__":
    app.run(debug=False)
