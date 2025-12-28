# -*- coding: utf-8 -*-
from flask import Flask, request, redirect, session, render_template_string, url_for
import sqlite3, os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "lawyer_final_gold_2025"
PASSWORD = "1234"

# إعداد قاعدة البيانات
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "lawyer_final_2025.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# القوائم (ComboBox كما طلبت)
COURTS = ["ابتدائي", "المجلس القضائي", "المحكمة الادارية", "المحكمة العليا", "مجلس الدولة", "محكمة التنازع",
          "الغرفة المدنية", "الغرفة العقارية", "الغرفة التجارية"]
ACTIONS_LIST = ["تبليغ محضر", "إيداع مذكرة", "طلب خبرة", "استئناف", "نقض", "تنفيذ"]
DEDUCTIONS_LIST = ["لا يوجد", "مصاريف قضائية", "رسوم تسجيل", "أتعاب خبير"]
COMPENSATIONS_LIST = ["لا يوجد", "تعويض مادي", "تعويض معنوي", "تعويض إجمالي"]

# إعداد الجدول
with get_db() as conn:
    conn.execute('''CREATE TABLE IF NOT EXISTS cases
                    (
                        id
                        INTEGER
                        PRIMARY
                        KEY
                        AUTOINCREMENT,
                        title
                        TEXT,
                        court
                        TEXT,
                        action
                        TEXT,
                        manual_action
                        TEXT,
                        sessions_manual
                        TEXT,
                        verdict
                        TEXT,
                        deduction
                        TEXT,
                        deduction_amount
                        TEXT,
                        compensation
                        TEXT,
                        compensation_amount
                        TEXT,
                        status
                        TEXT,
                        payment_status
                        TEXT,
                        date
                        TEXT
                    )''')

LAYOUT = """
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>منظومة مكتب المنازعات المحترف | 2025</title>
<style>
:root { --primary: #1a2a3a; --accent: #c9a66b; --success: #27ae60; --danger: #e74c3c; --info: #3498db; --bg: #f4f7f6; }
body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: var(--bg); margin: 0; padding: 10px; direction: rtl; }
.container { max-width: 1450px; margin: auto; }
.header { background: var(--primary); color: white; padding: 15px; border-radius: 12px; display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }
.stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 10px; margin-bottom: 15px; }
.stat-card { padding: 8px; border-radius: 8px; text-align: center; text-decoration: none; color: white !important; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
.stat-card h3 { font-size: 11px; margin: 0; opacity: 0.9; }
.stat-card p { margin: 2px 0 0; font-size: 15px; font-weight: bold; }
.card-total { background: #34495e; } .card-next { background: var(--danger); } .card-fin { background: var(--success); } .card-ong { background: var(--info); }
.main-card { background: white; padding: 20px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); margin-bottom: 20px; }
.form-group { display: flex; align-items: center; margin-bottom: 10px; gap: 15px; }
.form-group label { width: 150px; font-weight: bold; font-size: 13px; color: var(--primary); }
input, select, textarea { padding: 8px; border: 1px solid #ddd; border-radius: 6px; flex: 1; font-size: 13px; box-sizing: border-box; }
button { background: var(--info); color: white; border: none; padding: 4px 10px; cursor: pointer; border-radius: 4px; font-weight: bold; font-size: 12px; }
table { width: 100%; border-collapse: collapse; background: white; border-radius: 10px; overflow: hidden; font-size: 11px; }
th { background: #f8fafc; padding: 8px; border-bottom: 2px solid #edf2f7; color: var(--primary); text-align: center; }
td { padding: 8px; border-bottom: 1px solid #edf2f7; text-align: center; }
.badge { padding: 4px 8px; border-radius: 15px; font-size: 10px; font-weight: bold; color: white; }
.st-جارية { background: var(--info); } .st-منتهية { background: var(--success); }
.pay-مسددة { background: var(--success); } .pay-غيرمسددة { background: var(--danger); } .pay-نزاع في التسديد { background: orange; }
.back-btn { display: inline-block; margin-bottom: 15px; background: #7f8c8d; color: white; padding: 8px 15px; text-decoration: none; border-radius: 6px; font-size: 13px; font-weight: bold; }
@media print { .no-print { display: none !important; } .main-card { box-shadow: none; border: 1px solid #000; padding: 20px; width:100%; } body { background: white; } }
</style>
</head>
<body><div class="container">{{ content | safe }}</div></body>
</html>
"""


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form.get("password") == PASSWORD:
            session["login"] = True
            return redirect(url_for("index"))
    return render_template_string(LAYOUT,
                                  content='<div class="main-card" style="max-width:400px; margin:100px auto; text-align:center;"><h2>دخول المنظومة 2025</h2><form method="post"><input type="password" name="password" placeholder="كلمة المرور" style="width:100%; margin-bottom:15px;" required><button type="submit" style="width:100%; padding:10px;">دخول</button></form></div>')


@app.route("/")
def index():
    if not session.get("login"): return redirect(url_for("login"))
    conn = get_db()
    cases = conn.execute("SELECT * FROM cases ORDER BY sessions_manual ASC").fetchall()
    today = datetime.now().strftime('%Y-%m-%d')
    next_s = conn.execute(
        "SELECT sessions_manual FROM cases WHERE sessions_manual >= ? ORDER BY sessions_manual ASC LIMIT 1",
        (today,)).fetchone()
    total = len(cases)
    fin = sum(1 for c in cases if c['status'] == 'منتهية')
    ong = sum(1 for c in cases if c['status'] == 'جارية')
    rows = ""
    for c in cases:
        rows += f"""<tr>
            <td>{c['id']}</td><td>{c['title']}</td><td>{c['court']}</td><td>{c['action']}</td><td>{c['manual_action']}</td>
            <td style="color:red; font-weight:bold;">{c['sessions_manual']}</td><td>{c['verdict']}</td>
            <td>{c['deduction']}</td><td>{c['deduction_amount']}</td>
            <td>{c['compensation']}</td><td>{c['compensation_amount']}</td>
            <td><span class="badge st-{c['status']}">{c['status']}</span></td>
            <td><span class="badge pay-{c['payment_status'].replace(' ', '')}">{c['payment_status']}</span></td>
            <td class="no-print">
                <a href="/print_one/{c['id']}"><button style="background:var(--success)">طباعة</button></a>
                <a href="/edit/{c['id']}"><button style="background:var(--info)">تعديل</button></a>
            </td>
        </tr>"""
    content = f"""<div class="header no-print"><h2>مكتب المنازعات المحترف 2025</h2><div><a href="/add"><button style="background:var(--success)">إضافة قضية +</button></a><a href="/report"><button style="background:var(--accent)">عرض الجدول الكامل</button></a><a href="/logout"><button style="background:var(--danger)">خروج</button></a></div></div>
    <div class="stats-grid no-print">
        <div class="stat-card card-total"><h3>إجمالي القضايا</h3><p>{total}</p></div>
        <div class="stat-card card-ong"><h3>قضايا جارية</h3><p>{ong}</p></div>
        <div class="stat-card card-fin"><h3>قضايا منتهية</h3><p>{fin}</p></div>
        <div class="stat-card card-next"><h3>أقرب جلسة</h3><p>{next_s['sessions_manual'] if next_s else 'لا يوجد'}</p></div>
    </div>
    <div class="main-card"><table><thead><tr><th>الرقم</th><th>قضية السيد</th><th>المحكمة</th><th>الإجراء</th><th>يدوي</th><th>الجلسة</th><th>المنطوق</th><th>اقتطاع</th><th>المبلغ</th><th>التعويض</th><th>المبلغ</th><th>الحالة</th><th>الأتعاب</th><th class="no-print">العمليات</th></tr></thead><tbody>{rows}</tbody></table></div>"""
    return render_template_string(LAYOUT, content=content)


@app.route("/add", methods=["GET", "POST"])
def add():
    if not session.get("login"): return redirect(url_for("login"))
    if request.method == "POST":
        f = request.form
        conn = get_db()
        conn.execute(
            "INSERT INTO cases (title, court, action, manual_action, sessions_manual, verdict, deduction, deduction_amount, compensation, compensation_amount, status, payment_status, date) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (f['title'], f['court'], f['action'], f['manual_action'], f['sessions_manual'], f['verdict'],
             f['deduction'], f['deduction_amount'], f['compensation'], f['compensation_amount'], f['status'],
             f['payment_status'], datetime.now().strftime('%Y-%m-%d')))
        conn.commit()
        return redirect(url_for("index"))

    court_opts = "".join([f'<option>{c}</option>' for c in COURTS])
    act_opts = "".join([f'<option>{a}</option>' for a in ACTIONS_LIST])
    ded_opts = "".join([f'<option>{d}</option>' for d in DEDUCTIONS_LIST])
    com_opts = "".join([f'<option>{co}</option>' for co in COMPENSATIONS_LIST])

    content = f'''<a href="/" class="back-btn no-print">رجوع</a>
    <div class="main-card"><h2>إضافة قضية جديدة</h2><form method="post">
    <div class="form-group"><label>قضية السيد</label><input name="title" required></div>
    <div class="form-group"><label>المحكمة</label><select name="court">{court_opts}</select></div>
    <div class="form-group"><label>الإجراء</label><select name="action">{act_opts}</select></div>
    <div class="form-group"><label>يدوي</label><input name="manual_action"></div>
    <div class="form-group"><label>الجلسة</label><input type="date" name="sessions_manual"></div>
    <div class="form-group"><label>المنطوق</label><textarea name="verdict"></textarea></div>
    <div class="form-group"><label>اقتطاع</label><select name="deduction">{ded_opts}</select></div>
    <div class="form-group"><label>المبلغ</label><input name="deduction_amount"></div>
    <div class="form-group"><label>التعويض</label><select name="compensation">{com_opts}</select></div>
    <div class="form-group"><label>المبلغ</label><input name="compensation_amount"></div>
    <div class="form-group"><label>الحالة</label><select name="status"><option>جارية</option><option>منتهية</option></select></div>
    <div class="form-group"><label>الأتعاب</label><select name="payment_status"><option>غير مسددة</option><option>مسددة</option><option>نزاع في التسديد</option></select></div>
    <button type="submit" style="width:100%; padding:10px; background:var(--success)">حفظ</button></form></div>'''
    return render_template_string(LAYOUT, content=content)


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    if not session.get("login"): return redirect(url_for("login"))
    conn = get_db()
    case = conn.execute("SELECT * FROM cases WHERE id=?", (id,)).fetchone()
    if request.method == "POST":
        f = request.form
        conn.execute(
            "UPDATE cases SET title=?, court=?, action=?, manual_action=?, sessions_manual=?, verdict=?, deduction=?, deduction_amount=?, compensation=?, compensation_amount=?, status=?, payment_status=? WHERE id=?",
            (f['title'], f['court'], f['action'], f['manual_action'], f['sessions_manual'], f['verdict'],
             f['deduction'], f['deduction_amount'], f['compensation'], f['compensation_amount'], f['status'],
             f['payment_status'], id))
        conn.commit()
        return redirect(url_for("index"))

    court_opts = "".join([f'<option {"selected" if c == case["court"] else ""}>{c}</option>' for c in COURTS])
    act_opts = "".join([f'<option {"selected" if a == case["action"] else ""}>{a}</option>' for a in ACTIONS_LIST])
    ded_opts = "".join(
        [f'<option {"selected" if d == case["deduction"] else ""}>{d}</option>' for d in DEDUCTIONS_LIST])
    com_opts = "".join(
        [f'<option {"selected" if co == case["compensation"] else ""}>{co}</option>' for co in COMPENSATIONS_LIST])

    content = f'''<a href="/" class="back-btn no-print">رجوع</a>
    <div class="main-card"><h2>تعديل القضية {id}</h2><form method="post">
    <div class="form-group"><label>قضية السيد</label><input name="title" value="{case['title']}" required></div>
    <div class="form-group"><label>المحكمة</label><select name="court">{court_opts}</select></div>
    <div class="form-group"><label>الإجراء</label><select name="action">{act_opts}</select></div>
    <div class="form-group"><label>يدوي</label><input name="manual_action" value="{case['manual_action']}"></div>
    <div class="form-group"><label>الجلسة</label><input type="date" name="sessions_manual" value="{case['sessions_manual']}"></div>
    <div class="form-group"><label>المنطوق</label><textarea name="verdict">{case['verdict']}</textarea></div>
    <div class="form-group"><label>اقتطاع</label><select name="deduction">{ded_opts}</select></div>
    <div class="form-group"><label>المبلغ</label><input name="deduction_amount" value="{case['deduction_amount']}"></div>
    <div class="form-group"><label>التعويض</label><select name="compensation">{com_opts}</select></div>
    <div class="form-group"><label>المبلغ</label><input name="compensation_amount" value="{case['compensation_amount']}"></div>
    <div class="form-group"><label>الحالة</label><select name="status"><option {"selected" if case['status'] == "جارية" else ""}>جارية</option><option {"selected" if case['status'] == "منتهية" else ""}>منتهية</option></select></div>
    <div class="form-group"><label>الأتعاب</label><select name="payment_status"><option {"selected" if case['payment_status'] == "غير مسددة" else ""}>غير مسددة</option><option {"selected" if case['payment_status'] == "مسددة" else ""}>مسددة</option><option {"selected" if case['payment_status'] == "نزاع في التسديد" else ""}>نزاع في التسديد</option></select></div>
    <button type="submit" style="width:100%; padding:10px; background:var(--info)">تحديث</button></form></div>'''
    return render_template_string(LAYOUT, content=content)


@app.route("/report")
def report():
    if not session.get("login"): return redirect(url_for("login"))
    conn = get_db()
    cases = conn.execute("SELECT * FROM cases ORDER BY date DESC").fetchall()
    rows = "".join([
                       f"<tr><td>{c['id']}</td><td>{c['title']}</td><td>{c['court']}</td><td>{c['action']}</td><td>{c['manual_action']}</td><td>{c['sessions_manual']}</td><td>{c['verdict']}</td><td>{c['deduction']}</td><td>{c['deduction_amount']}</td><td>{c['compensation']}</td><td>{c['compensation_amount']}</td><td>{c['status']}</td><td>{c['payment_status']}</td></tr>"
                       for c in cases])
    content = f'''<div class="no-print"><a href="/" class="back-btn">رجوع</a> <button onclick="window.print()" style="background:var(--success)">طباعة الجدول الشامل</button></div>
    <div class="main-card"><h2>الجدول الكامل لجميع القضايا - 2025</h2>
    <table><thead><tr><th>الرقم</th><th>اقضية السيد</th><th>المحكمة</th><th>الإجراء</th><th>يدوي</th><th>الجلسة</th><th>المنطوق</th><th>اقتطاع</th><th>المبلغ</th><th>التعويض</th><th>المبلغ</th><th>الحالة</th><th>الأتعاب</th></tr></thead><tbody>{rows}</tbody></table>
    <div style="margin-top:50px; text-align:left; font-weight:bold;">
        <p>توقيع وختم المكتب</p>
        <p>بتاريخ: {datetime.now().strftime('%Y-%m-%d')}</p>
    </div></div>'''
    return render_template_string(LAYOUT, content=content)


@app.route("/print_one/<int:id>")
def print_one(id):
    if not session.get("login"): return redirect(url_for("login"))
    conn = get_db()
    c = conn.execute("SELECT * FROM cases WHERE id=?", (id,)).fetchone()
    content = f'''<div class="no-print"><a href="/" class="back-btn">رجوع</a> <button onclick="window.print()" style="background:var(--success)">طباعة الوصل</button></div>
    <div class="main-card">
        <h2 style="text-align:center; border-bottom: 2px solid var(--primary); padding-bottom:10px;">تفاصيل قضية السيد: {c['title']}</h2>
        <div style="font-size:16px; line-height:1.8;">
            <p><b>رقم الملف:</b> {c['id']}</p>
            <p><b>المحكمة المختصة:</b> {c['court']}</p>
            <p><b>نوع الإجراء:</b> {c['action']} ({c['manual_action']})</p>
            <p><b>تاريخ الجلسة:</b> {c['sessions_manual']}</p>
            <hr>
            <p><b>منطوق الحكم / القرار:</b><br>{c['verdict']}</p>
            <hr>
            <p><b>الاقتطاع:</b> {c['deduction']} | <b>المبلغ:</b> {c['deduction_amount']}</p>
            <p><b>التعويض:</b> {c['compensation']} | <b>المبلغ:</b> {c['compensation_amount']}</p>
            <p><b>حالة القضية:</b> {c['status']}</p>
            <p><b>حالة الأتعاب:</b> {c['payment_status']}</p>
        </div>
        <div style="margin-top:50px; text-align:left; font-weight:bold;">
            <p>توقيع وختم المكتب</p>
            <p>بتاريخ: {datetime.now().strftime('%Y-%m-%d')}</p>
        </div>
    </div>'''
    return render_template_string(LAYOUT, content=content)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
