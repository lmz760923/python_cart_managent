---
title: 用车管理系统后端 skill
---

# 用车管理系统后端 skill

## 适用场景
- 快速实现基于 Flask 的 RESTful API
- 支持用户注册、登录、车辆管理、用车申请、审批等功能
- 适合小型管理系统、教学演示、原型开发

## 技能说明
- 使用 Flask 框架，路由清晰，接口风格统一
- 使用 SQLite 作为数据库，便于本地开发和测试
- 通过 jsonify 返回标准 JSON 响应，便于前后端分离
- 支持静态文件和模板渲染，可扩展为动态页面

## 关键代码片段

### 用户注册接口
```python
@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    # ...数据库操作...
    return jsonify({'msg': '注册成功'})
```

### 用户登录接口
```python
@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    # ...数据库校验...
    return jsonify({'msg': '登录成功', 'user_id': user[0]})
```

### 车辆管理接口
```python
@app.route('/api/car', methods=['POST'])
def add_car():
    # ...添加车辆...
    return jsonify({'msg': '添加成功'})

@app.route('/api/car/<int:car_id>', methods=['DELETE'])
def delete_car(car_id):
    # ...删除车辆...
    return jsonify({'msg': '删除成功'})
```

### 用车申请与审批
```python
@app.route('/api/request', methods=['POST'])
def request_car():
    # ...提交用车申请...
    return jsonify({'msg': 'Request submitted'})

@app.route('/api/approve', methods=['POST'])
def approve():
    # ...审批操作...
    return jsonify({'msg': '审批完成'})
```

### 模板渲染首页
```python
@app.route('/template_index')
def template_index():
    return render_template('index.html', title="用车管理系统")
```

## 依赖
- Flask
- sqlite3（Python 标准库）

## 适用文件
- backend/app.py
- backend/templates/index.html

## 作者
GitHub Copilot
