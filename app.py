from flask import Flask, render_template, request, redirect
import mysql.connector
import random
import os
from urllib.parse import urlparse
 
app = Flask(__name__)
 
# 🔥 GET DATABASE URL
db_url = os.getenv("mysql://root:gAXsiOPIRGnGeyWKMjMeCLIAkjKtvNVI@ballast.proxy.rlwy.net:27294/railway")
 
# 👉 fallback for local testing (IMPORTANT)
if not db_url:
    db_url = "mysql://root:gAXsiOPIRGnGeyWKMjMeCLIAkjKtvNVI@ballast.proxy.rlwy.net:27294/railway"
 
url = urlparse(db_url)
 
# 🔥 DATABASE CONNECTION
db = mysql.connector.connect(
    host=url.hostname,
    user=url.username,
    password=url.password,
    database=url.path[1:],   # ✅ correct way (remove "/")
    port=url.port
)



cursor = db.cursor()

# HOME (handles both normal + edit mode)
@app.route('/')
def index():
    cursor.execute("SELECT * FROM customer")
    data = cursor.fetchall()

    edit_id = request.args.get('edit_id')

    customer = None
    if edit_id:
        cursor.execute("SELECT * FROM customer WHERE id=%s", (edit_id,))
        customer = cursor.fetchone()

    return render_template('index.html', customers=data, customer=customer)


# CREATE
@app.route('/add', methods=['POST'])
def add():
    name = request.form['name']
    mobile = request.form['mobile']
    amount = request.form['amount']
    location = request.form['location']
    cursor.execute("SELECT MAX(id) FROM customer")
    result = cursor.fetchone()
 
    if result[0] is None:
            id = 1
    else:
            id = result[0] + 1
    query = "INSERT INTO customer (id, name, mobile, amount, location) VALUES (%s,%s,%s,%s,%s)"
    cursor.execute(query, (id, name, mobile, amount, location))
    db.commit()

    return redirect('/')


# DELETE
@app.route('/delete/<int:id>')
def delete(id):
    cursor.execute("DELETE FROM customer WHERE id=%s", (id,))
    db.commit()
    return redirect('/')


# UPDATE
@app.route('/update/<int:id>', methods=['POST'])
def update(id):
    name = request.form['name']
    mobile = request.form['mobile']
    amount = request.form['amount']
    location = request.form['location']

    query = "UPDATE customer SET name=%s, mobile=%s, amount=%s, location=%s WHERE id=%s"
    cursor.execute(query, (name, mobile, amount, location, id))
    db.commit()

    return redirect('/')


if __name__ == '__main__':
    app.run(debug=True)