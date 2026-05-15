---
title: 用车管理系统前端交互 skill
---

# 用车管理系统前端交互 skill

## 适用场景
- 需要快速实现前端与后端 API 的交互逻辑
- 需要实现注册、登录、车辆管理、审批等功能的 JS 代码模板

## 技能说明
- 使用 fetch 进行 API 请求，支持 POST/GET/DELETE 等常用方法
- 通过 classList.toggle 实现 tab 切换和 UI 状态高亮
- 通过 showTip、showModal 等函数实现全局提示和弹窗
- 通过 appendMessage 实现聊天消息追加
- 通过 switchTab 实现多页面切换

## 关键代码片段

### fetch 注册请求
```javascript
fetch('/api/register', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({username, password})
})
.then(res => res.json().then(data => ({status: res.status, data})))
.then(({status, data}) => {
    if (status === 200) {
        showTip('注册成功，请登录');
        switchTab('login');
    } else {
        showTip(data.msg);
    }
});
```

### classList.toggle 用法
```javascript
element.classList.toggle('active', isActive);
```

### 全局提示
```javascript
function showTip(msg) {
    // ...
}
```

### Tab 切换
```javascript
function switchTab(tab) {
    // ...
}
```

## 依赖
- 纯原生 JavaScript，无需第三方库
- 需配合后端 API 使用

## 适用文件
- frontend/main.js
- frontend/index.html

## 作者
GitHub Copilot
