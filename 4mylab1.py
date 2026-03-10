from flask import Flask, request, redirect, render_template_string, send_file, session, url_for
import mysql.connector
import csv

app = Flask(__name__)
app.secret_key = "supersecretkey"
# ===========================
# MySQL Connection
# ===========================
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="2903",
    database="4mylab"
)
cursor = db.cursor(buffered=True)

# ===========================
# Ensure Default Admin Exists
# ===========================
cursor.execute("SELECT COUNT(*) FROM admins")
if cursor.fetchone()[0] == 0:
    cursor.execute(
        "INSERT INTO admins (username,email,password,status) VALUES (%s,%s,%s,'approved')",
        ("hey", "admin@email.com", "29")
    )
    db.commit()
    print("Default admin created: username='hey', password='29'")

# ===========================
# Main HTML Template
# ===========================
HTML = """ 
<!DOCTYPE html>
<html>
<head>
<title>Student Management Information System</title>
<style>
body{font-family:'Segoe UI',Arial,sans-serif;background:#f4f7f9;margin:0;padding:0;color:#333;}
h1,h3,h2{margin:0;padding:0;}
h1{text-align:center;color:#2c3e50;margin:20px 0;font-size:28px;}
.container{width:95%;margin:auto;}
.form, .student-table-container{background:white;padding:25px;border-radius:8px;box-shadow:0 4px 12px rgba(0,0,0,0.1);margin-bottom:20px;}
.form input,textarea{width:100%;padding:10px;margin:8px 0;border:1px solid #ccc;border-radius:5px;}
.buttons button{padding:10px 15px;margin:5px;border:none;cursor:pointer;font-weight:bold;border-radius:5px;}
.add{background:#27ae60;color:white;}
.update{background:#2980b9;color:white;}
.delete{background:#c0392b;color:white;}
.clear{background:#7f8c8d;color:white;}
table{width:100%;border-collapse:collapse;}
th{background:#34495e;color:white;padding:12px;text-align:center;}
td{border:1px solid #ddd;padding:10px;text-align:center;}
tr:hover{background:#f1f1f1;}
.searchbox{margin:15px 0;text-align:right;}
.searchbox input{padding:8px;border-radius:5px;border:1px solid #ccc;width:250px;}
.pagination{text-align:center;margin-top:15px;}
.pagination a{padding:6px 12px;background:#3498db;color:white;margin:2px;text-decoration:none;border-radius:5px;}
.pending-button{padding:10px 20px; background:#f39c12; color:white; text-decoration:none; border-radius:5px; font-weight:bold; display:inline-block; margin:15px auto;text-align:center;}
.admin-container{background:white;padding:40px;border-radius:10px;width:420px;box-shadow:0 4px 15px rgba(0,0,0,0.2);margin:40px auto;}
.admin-container input{width:100%;padding:10px;margin:10px 0;border-radius:5px;border:1px solid #ccc;}
.admin-container button{width:100%;padding:12px;background:#2980b9;border:none;color:white;font-size:16px;border-radius:5px;cursor:pointer;}
.admin-container button:hover{background:#1f6694;}
.blinking-logo{width:150px;display:block;margin:auto;animation:blink 1s infinite;}
@keyframes blink {0%,50%,100%{opacity:1}25%,75%{opacity:0}}
</style>
<script>
function fillForm(id,student_id,name,email,gender,contact,dob,address){
document.getElementById("id").value=id
document.getElementById("student_id").value=student_id
document.getElementById("name").value=name
document.getElementById("email").value=email
document.getElementById("gender").value=gender
document.getElementById("contact").value=contact
document.getElementById("dob").value=dob
document.getElementById("address").value=address
}
function clearForm(){document.getElementById("studentForm").reset()}
function confirmDelete(){return confirm("Delete this student?")}
function setAction(form,action){form.action=action}
function liveSearch(){
let keyword=document.getElementById("search").value
fetch("/live_search?keyword="+keyword)
.then(res=>res.text())
.then(data=>{document.getElementById("tableBody").innerHTML=data})
}
function togglePassword(id){
    var x = document.getElementById(id);
    if(x.type === "password"){x.type="text"}else{x.type="password"}
}
</script>
</head>
<body>

{% if session.get("admin_logged_in") %}

<h1>Welcome, {{session.get("admin_username")}}</h1>
<h3 style="text-align:center;">Total Students: {{total}}</h3>

<div class="container">

<!-- Pending Admin Approval Button -->
<div style="text-align:center;">
  <a href="/pending_admins_dashboard" class="pending-button">Pending Admin Approvals</a>
</div>

<!-- Student Form -->
<div class="form">
<form id="studentForm" method="POST" action="/add">
<input type="hidden" name="id" id="id">
<input type="text" name="student_id" id="student_id" placeholder="Student ID" required>
<input type="text" name="name" id="name" placeholder="Name" required>
<input type="email" name="email" id="email" placeholder="Email">
<input type="text" name="gender" id="gender" placeholder="Gender">
<input type="text" name="contact" id="contact" placeholder="Contact">
<input type="date" name="dob" id="dob">
<textarea name="address" id="address" placeholder="Address"></textarea>
<div class="buttons">
<button type="submit" class="add">Add</button>
<button type="submit" class="update" onclick="setAction(this.form,'/update')">Update</button>
<button type="submit" class="delete" onclick="return confirmDelete();setAction(this.form,'/delete')">Delete</button>
<button type="button" class="clear" onclick="clearForm()">Clear</button>
<a href="/admin/logout" class="clear">Logout</a>
</div>
</form>
</div>

<!-- Search + Export -->
<div class="searchbox">
<input type="text" id="search" placeholder="Live Search..." onkeyup="liveSearch()">
<a href="/export">Export CSV</a>
</div>

<!-- Student Table -->
<div class="student-table-container">
<table>
<tr>
<th>ID</th>
<th>Student ID</th>
<th>Name</th>
<th>Email</th>
<th>Gender</th>
<th>Contact</th>
<th>DOB</th>
<th>Address</th>
<th>Select</th>
</tr>
<tbody id="tableBody">
{% for s in students %}
<tr>
<td>{{s[0]}}</td>
<td>{{s[1]}}</td>
<td>{{s[2]}}</td>
<td>{{s[3]}}</td>
<td>{{s[4]}}</td>
<td>{{s[5]}}</td>
<td>{{s[6]}}</td>
<td>{{s[7]}}</td>
<td><button onclick="fillForm('{{s[0]}}','{{s[1]}}','{{s[2]}}','{{s[3]}}','{{s[4]}}','{{s[5]}}','{{s[6]}}','{{s[7]}}')">Select</button></td>
</tr>
{% endfor %}
</tbody>
</table>
</div>

<div class="pagination">
{% for p in pages %}
<a href="/?page={{p}}">{{p}}</a>
{% endfor %}
</div>

{% else %}

<!-- ADMIN LOGIN / SIGNUP -->
<div class="admin-container">
<img src="{{ url_for('static', filename='logo.gif') }}" alt="System Logo" class="blinking-logo">
<h1 style="text-align:center;color:#2980b9;">Student Management Information System</h1>
<h2>Admin Portal</h2>

<h3>Login</h3>
<form method="POST" action="/admin/login">
<input name="username" placeholder="Username" required>
<input type="password" id="loginpass" name="password" placeholder="Password" required>
<input type="checkbox" onclick="togglePassword('loginpass')"> Show Password
<button type="submit">Login</button>
</form>

<hr>
<h3>Sign Up</h3>
<form method="POST" action="/admin/signup">
<input name="username" placeholder="Username" required>
<input name="email" placeholder="Email" required>
<input type="password" id="signpass" name="password" placeholder="Password" required>
<input type="checkbox" onclick="togglePassword('signpass')"> Show Password
<button type="submit">Sign Up</button>
</form>

</div>
{% endif %}
</body>
</html>
"""

# ===========================
# Student & Admin Routes
# ===========================
@app.route("/")
def home():
    if not session.get("admin_logged_in"):
        return render_template_string(HTML)
    
    page=int(request.args.get("page",1))
    limit=10
    offset=(page-1)*limit
    sort=request.args.get("sort","id")
    if sort not in ["id","student_id","name"]: sort="id"
    cursor.execute(f"SELECT * FROM students ORDER BY {sort} LIMIT %s OFFSET %s",(limit,offset))
    data=cursor.fetchall()
    cursor.execute("SELECT COUNT(*) FROM students")
    total=cursor.fetchone()[0]
    total_pages=(total//limit)+1
    pages=range(1,total_pages+1)
    return render_template_string(HTML,students=data,pages=pages,total=total)

@app.route("/live_search")
def live_search():
    keyword=request.args.get("keyword","")
    cursor.execute("SELECT * FROM students WHERE name LIKE %s OR student_id LIKE %s",("%"+keyword+"%","%"+keyword+"%"))
    data=cursor.fetchall()
    rows=""
    for s in data:
        rows+=f"<tr><td>{s[0]}</td><td>{s[1]}</td><td>{s[2]}</td><td>{s[3]}</td><td>{s[4]}</td><td>{s[5]}</td><td>{s[6]}</td><td>{s[7]}</td><td><button onclick=\"fillForm('{s[0]}','{s[1]}','{s[2]}','{s[3]}','{s[4]}','{s[5]}','{s[6]}','{s[7]}')\">Select</button></td></tr>"
    return rows

@app.route("/add",methods=["POST"])
def add():
    dob=request.form["dob"] if request.form["dob"] else None
    cursor.execute("INSERT INTO students (student_id,name,email,gender,contact,dob,address) VALUES (%s,%s,%s,%s,%s,%s,%s)",
                   (request.form["student_id"],request.form["name"],request.form["email"],request.form["gender"],request.form["contact"],dob,request.form["address"]))
    db.commit()
    return redirect("/")

@app.route("/update",methods=["POST"])
def update():
    dob=request.form["dob"] if request.form["dob"] else None
    cursor.execute("UPDATE students SET student_id=%s,name=%s,email=%s,gender=%s,contact=%s,dob=%s,address=%s WHERE id=%s",
                   (request.form["student_id"],request.form["name"],request.form["email"],request.form["gender"],request.form["contact"],dob,request.form["address"],request.form["id"]))
    db.commit()
    return redirect("/")

@app.route("/delete",methods=["POST"])
def delete():
    cursor.execute("DELETE FROM students WHERE id=%s",(request.form["id"],))
    db.commit()
    return redirect("/")

@app.route("/export")
def export():
    cursor.execute("SELECT * FROM students")
    data=cursor.fetchall()
    file="students.csv"
    with open(file,"w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(["ID","StudentID","Name","Email","Gender","Contact","DOB","Address"])
        writer.writerows(data)
    return send_file(file,as_attachment=True)

@app.route("/admin/signup",methods=["POST"])
def admin_signup():
    username=request.form["username"]
    email=request.form["email"]
    password=request.form["password"]
    cursor.execute("INSERT INTO admins (username,email,password,status) VALUES (%s,%s,%s,'pending')",(username,email,password))
    db.commit()
    return "Sign Up successful! Waiting for admin approval."

@app.route("/admin/login",methods=["POST"])
def admin_login():
    username=request.form["username"]
    password=request.form["password"]
    cursor.execute("SELECT * FROM admins WHERE username=%s AND password=%s",(username,password))
    admin=cursor.fetchone()
    if admin and admin[4]=="approved":
        session["admin_logged_in"]=True
        session["admin_username"]=username
        return redirect("/")
    return "Invalid username, password, or pending approval."

@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect("/")

@app.route("/admin/approve",methods=["POST"])
def approve_admin():
    admin_id=request.form["id"]
    cursor.execute("UPDATE admins SET status='approved' WHERE id=%s",(admin_id,))
    db.commit()
    return redirect("/pending_admins_dashboard")

@app.route("/pending_admins_dashboard")
def pending_admins_dashboard():
    if not session.get("admin_logged_in"):
        return redirect("/")
    cursor.execute("SELECT * FROM admins WHERE status='pending'")
    pending_admins = cursor.fetchall()
    dashboard_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Pending Admin Approval Dashboard</title>
        <style>
            body{font-family:'Segoe UI',Arial,sans-serif;background:#f4f7f9;margin:0;padding:0;color:#333;}
            h1{text-align:center; color:#2980b9; margin:30px 0;font-size:26px;}
            .container{width:90%; margin:auto; margin-top:20px;}
            table{width:100%; border-collapse:collapse; background:white; border-radius:8px; overflow:hidden; box-shadow:0 4px 12px rgba(0,0,0,0.1);}
            th{background:#34495e; color:white; padding:12px;text-align:center;}
            td{border-bottom:1px solid #ddd;padding:10px;text-align:center;}
            tr:hover{background:#f1f1f1;}
            .back-button{display:block; width:220px; margin:25px auto; padding:12px; background:#2980b9; color:white; text-align:center; text-decoration:none; border-radius:5px; font-weight:bold;}
            button.approve{padding:6px 12px; background:#27ae60; color:white; border:none; border-radius:4px; cursor:pointer;}
        </style>
    </head>
    <body>
        <h1>Pending Admin Approval Dashboard</h1>
        <div class="container">
            <table>
                <tr><th>ID</th><th>Username</th><th>Email</th><th>Action</th></tr>
                {% for a in pending_admins %}
                <tr>
                    <td>{{a[0]}}</td>
                    <td>{{a[1]}}</td>
                    <td>{{a[2]}}</td>
                    <td>
                        <form method="POST" action="/admin/approve">
                            <input type="hidden" name="id" value="{{a[0]}}">
                            <button class="approve" type="submit">Approve</button>
                        </form>
                    </td>
                </tr>
                {% endfor %}
            </table>
            <a class="back-button" href="/">Back to Dashboard</a>
        </div>
    </body>
    </html>
    """
    return render_template_string(dashboard_html, pending_admins=pending_admins)

if __name__=="__main__":
    app.run(debug=True)