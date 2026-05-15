
from flask import Flask, request, jsonify, send_from_directory, render_template
import sqlite3
import os

app = Flask(__name__, static_folder="../frontend", template_folder="templates")
# 模板渲染首页
@app.route('/template_index')
def template_index():
    return render_template('index.html', title="用车管理系统")
DB_PATH = os.path.join(os.path.dirname(__file__), 'car_manage.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS cars (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        car_number TEXT NOT NULL UNIQUE,
        status TEXT NOT NULL
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        car_id INTEGER,
        request_time TEXT,
        status TEXT,
        FOREIGN KEY(user_id) REFERENCES users(id),
        FOREIGN KEY(car_id) REFERENCES cars(id)
    )''')
    conn.commit()
    conn.close()


# 用户注册
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    if not username or not password:
        return jsonify({'msg': '用户名和密码不能为空'}), 400
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, password))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({'msg': '用户名已存在'}), 400
    conn.close()
    return jsonify({'msg': '注册成功'})

# 用户登录
@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT id FROM users WHERE username=? AND password=?', (username, password))
    user = c.fetchone()
    conn.close()
    if user:
        return jsonify({'msg': '登录成功', 'user_id': user[0]})
    else:
        return jsonify({'msg': '用户名或密码错误'}), 401

@app.route('/api/init', methods=['POST'])
def api_init():
    init_db()
    return jsonify({'msg': 'Database initialized'})

@app.route('/api/cars', methods=['GET'])
def get_cars():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''SELECT cars.id, cars.car_number, cars.status, u.username
                 FROM cars
                 LEFT JOIN requests r ON cars.id = r.car_id AND r.status = 'pending'
                 LEFT JOIN users u ON r.user_id = u.id''')
    cars = [{'id': row[0], 'car_number': row[1], 'status': row[2], 'applicant': row[3]} for row in c.fetchall()]
    conn.close()
    return jsonify(cars)


# 新增车辆
@app.route('/api/car', methods=['POST'])
def add_car():
    data = request.json
    car_number = data.get('car_number')
    status = data.get('status', '空闲')
    if not car_number:
        return jsonify({'msg': '车牌不能为空'}), 400
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute('INSERT INTO cars (car_number, status) VALUES (?, ?)', (car_number, status))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({'msg': '车牌已存在'}), 400
    conn.close()
    return jsonify({'msg': '添加成功'})

# 删除车辆
@app.route('/api/car/<int:car_id>', methods=['DELETE'])
def delete_car(car_id):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('DELETE FROM cars WHERE id=?', (car_id,))
    conn.commit()
    conn.close()
    return jsonify({'msg': '删除成功'})

@app.route('/api/request', methods=['POST'])
def request_car():
    data = request.json
    user_id = data.get('user_id')
    car_id = data.get('car_id')
    request_time = data.get('request_time')
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('INSERT INTO requests (user_id, car_id, request_time, status) VALUES (?, ?, ?, ?)',
              (user_id, car_id, request_time, 'pending'))
    conn.commit()
    conn.close()
    return jsonify({'msg': 'Request submitted'})


# 申请历史
@app.route('/api/history')
def history():
    user_id = request.args.get('user_id')
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''SELECT cars.car_number, requests.request_time, requests.status
                 FROM requests JOIN cars ON requests.car_id = cars.id
                 WHERE requests.user_id=? ORDER BY requests.request_time DESC''', (user_id,))
    data = [{'car_number': row[0], 'request_time': row[1], 'status': row[2]} for row in c.fetchall()]
    conn.close()
    return jsonify(data)

# 待审批列表（所有pending）
@app.route('/api/approve-list')
def approve_list():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''SELECT requests.id, cars.car_number, users.username, requests.request_time
                 FROM requests JOIN cars ON requests.car_id = cars.id
                 JOIN users ON requests.user_id = users.id
                 WHERE requests.status = 'pending' ORDER BY requests.request_time DESC''')
    data = [{'id': row[0], 'car_number': row[1], 'username': row[2], 'request_time': row[3]} for row in c.fetchall()]
    conn.close()
    return jsonify(data)

# 审批操作
@app.route('/api/approve', methods=['POST'])
def approve():
    data = request.json
    req_id = data.get('id')
    status = data.get('status')
    if status not in ('approved', 'rejected'):
        return jsonify({'msg': '状态错误'}), 400
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('UPDATE requests SET status=? WHERE id=?', (status, req_id))
    conn.commit()
    conn.close()
    return jsonify({'msg': '审批完成'})

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_frontend(path):
    if path != "" and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory(app.static_folder, 'index.html')

if __name__ == '__main__':
    init_db()
    app.run()
