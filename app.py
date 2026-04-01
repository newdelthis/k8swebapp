import os
import time
from flask import Flask, request, render_template_string
import mysql.connector

app = Flask(__name__)

# Simple HTML interface
HTML_PAGE = """
<!DOCTYPE html>
<html>
<head><title>Inventory Manager</title></head>
<body>
    <h2>Add a Product</h2>
    <form method="POST" action="/">
        <label>Name:</label> <input type="text" name="name" required><br><br>
        <label>Price:</label> <input type="number" step="0.01" name="price" required><br><br>
        <label>Quantity:</label> <input type="number" name="quantity" required><br><br>
        <input type="submit" value="Add Product">
    </form>
    <hr>
    <h2>Product List</h2>
    <ul>
        {% for product in products %}
            <li>{{ product[1] }} - ${{ product[2] }} (Qty: {{ product[3] }})</li>
        {% endfor %}
    </ul>
</body>
</html>
"""

def get_db_connection():
    # Retry logic because the DB might take a moment to start
    retries = 5
    while retries > 0:
        try:
            return mysql.connector.connect(
                host=os.environ.get('DB_HOST', 'localhost'),
                user=os.environ.get('DB_USER', 'root'),
                password=os.environ.get('DB_PASSWORD', 'supersecret'),
                database=os.environ.get('DB_NAME', 'inventory')
            )
        except mysql.connector.Error:
            retries -= 1
            time.sleep(3)
    return None

@app.route('/', methods=['GET', 'POST'])
def index():
    conn = get_db_connection()
    if not conn:
        return "Database connection failed.", 500
        
    cursor = conn.cursor()

    if request.method == 'POST':
        name = request.form['name']
        price = request.form['price']
        quantity = request.form['quantity']
        cursor.execute('INSERT INTO products (name, price, quantity) VALUES (%s, %s, %s)', (name, price, quantity))
        conn.commit()

    cursor.execute('SELECT * FROM products')
    products = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template_string(HTML_PAGE, products=products)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
