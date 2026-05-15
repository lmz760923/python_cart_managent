// 全局提示DIV
function showTip(msg) {
    const tipDiv = document.getElementById('tip-div');
    tipDiv.textContent = msg;
    tipDiv.style.display = 'block';
    tipDiv.style.opacity = '1';
    setTimeout(() => {
        tipDiv.style.opacity = '0';
        setTimeout(() => { tipDiv.style.display = 'none'; }, 400);
    }, 2000);
}
// 历史记录和审批弹窗
function showModal(title, content) {
    // 先移除旧的modal
    const oldModal = document.getElementById('custom-modal');
    if (oldModal) oldModal.parentNode.removeChild(oldModal);
    // 创建新modal
    const modal = document.createElement('div');
    modal.id = 'custom-modal';
    modal.className = 'modal';
    modal.innerHTML = `<div class="modal-content" id="custom-modal-content"><h3>${title}</h3>${content}<div style="text-align:right;margin-top:18px;"><button onclick="closeCustomModal()">关闭</button></div></div>`;
    document.body.appendChild(modal);
    modal.style.display = 'flex';
    modal.style.opacity = '1';
    modal.style.pointerEvents = 'auto';
}
function closeCustomModal() {
    const modal = document.getElementById('custom-modal');
    if (modal) {
        modal.parentNode.removeChild(modal);
    }
}

document.getElementById('history-btn').onclick = function() {
    if (!currentUser) {
        showTip('请先登录');
        showLogin();
        return;
    }
    fetch(`/api/history?user_id=${currentUser.user_id}`)
        .then(res => res.json())
        .then(list => {
            let html = '<ul style="padding-left:0;">';
            if (list.length === 0) html += '<li>暂无申请记录</li>';
            else list.forEach(r => {
                html += `<li style='margin-bottom:8px;'>车辆:${r.car_number} 时间:${r.request_time} 状态:${r.status}</li>`;
            });
            html += '</ul>';
            showModal('申请历史', html);
        });
};

document.getElementById('approve-btn').onclick = function() {
    fetch('/api/approve-list')
        .then(res => res.json())
        .then(list => {
            let html = '<ul style="padding-left:0;">';
            if (list.length === 0) html += '<li>暂无待审批申请</li>';
            else list.forEach(r => {
                html += `<li style='margin-bottom:8px;'>车辆:${r.car_number} 申请人:${r.username} 时间:${r.request_time} <button onclick=\"approveRequest(${r.id},'approved')\">通过</button> <button onclick=\"approveRequest(${r.id},'rejected')\">拒绝</button></li>`;
            });
            html += '</ul>';
            showModal('用车审批', html);
        })
        .catch((error) => {
            showTip('加载审批列表失败:' + error.message);
        });
};

function approveRequest(id, status) {
    fetch('/api/approve', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({id, status})
    })
    .then(res => res.json())
    .then(data => {
        showTip(data.msg);
        closeCustomModal();
    });
}

let currentUser = null;
const chatBox = document.getElementById('chat-box');
const userInput = document.getElementById('user-input');

// 登录/注册弹窗相关
function showLogin() {
    switchTab('login');
}
function showRegister() {
    switchTab('register');
}
function hideModals() {}

function login(e) {
    e.preventDefault();
    const username = document.getElementById('login-username').value.trim();
    const password = document.getElementById('login-password').value.trim();
    fetch('/api/login', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({username, password})
    })
    .then(res => res.json().then(data => ({status: res.status, data})))
    .then(({status, data}) => {
        if (status === 200) {
            currentUser = {username, user_id: data.user_id};
            updateUserInfo();
            showTip('登录成功，欢迎 ' + username);
            appendMessage('登录成功，欢迎 ' + username, 'bot');
            switchTab('chat');
        } else {
            showTip(data.msg);
        }
    });
    return false;
}

function register(e) {
    debugger;
    e.preventDefault();
    const username = document.getElementById('register-username').value.trim();
    const password = document.getElementById('register-password').value.trim();
    fetch('/api/register', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({username, password})
    })
    .then(res => {return res.json().then(data => {return {status: res.status, data}})})
    .then(({status, data}) => {
        if (status === 200) {
            showTip('注册成功，请登录');
            switchTab('login');
        } else {
            showTip(data.msg);
        }
    });
    return false;
}

function updateUserInfo() {
    const info = document.getElementById('user-info');
    if (currentUser) {
        info.textContent = '当前用户：' + currentUser.username;
    } else {
        info.textContent = '';
    }
}

function appendMessage(msg, sender) {
    const div = document.createElement('div');
    div.className = sender === 'user' ? 'user-msg' : 'bot-msg';
    div.textContent = msg;
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
}

function sendMessage() {
    const msg = userInput.value.trim();
    if (!msg) return;
    appendMessage(msg, 'user');
    userInput.value = '';
    if (!currentUser) {
        appendMessage('请先登录！', 'bot');
        showLogin();
        return;
    }
    // 简单命令解析
    if (msg.startsWith('申请用车')) {
        const carId = msg.replace(/[^0-9]/g, '');
        if (!carId) {
            appendMessage('请输入正确的车辆编号', 'bot');
            return;
        }
        fetch('/api/request', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({user_id: currentUser.user_id, car_id: carId, request_time: new Date().toISOString()})
        })
        .then(res => res.json())
        .then(data => appendMessage(data.msg, 'bot'));
    } else if (msg === '查看车辆') {
        fetch('/api/cars')
            .then(res => res.json())
            .then(cars => {
                if (cars.length === 0) {
                    appendMessage('暂无车辆信息', 'bot');
                } else {
                    appendMessage('车辆列表：', 'bot');
                    cars.forEach(car => {
                        let info = `编号:${car.id} 车牌:${car.car_number} 状态:${car.status}`;
                        if (car.applicant) info += ` 申请人:${car.applicant}`;
                        appendMessage(info, 'bot');
                    });
                }
            });
    } else {
        appendMessage('支持命令：\n1. 申请用车 车辆编号\n2. 查看车辆', 'bot');
    }
}

userInput.addEventListener('keydown', function(e) {
    if (e.key === 'Enter') sendMessage();
});

// 初始欢迎
appendMessage('欢迎使用用车管理系统！\n支持命令：\n1. 申请用车 车辆编号\n2. 查看车辆', 'bot');

// 车辆管理相关
function loadCarList() {
    fetch('/api/cars')
        .then(res => res.json())
        .then(cars => {
            const carList = document.getElementById('car-list');
            carList.innerHTML = '';
            cars.forEach(car => {
                const li = document.createElement('li');
                li.textContent = `编号:${car.id} 车牌:${car.car_number} 状态:${car.status} `;
                const delBtn = document.createElement('button');
                delBtn.textContent = '删除';
                delBtn.onclick = function() { deleteCar(car.id); };
                li.appendChild(delBtn);
                carList.appendChild(li);
            });
        });
}

function addCar(e) {
    e.preventDefault();
    const carNumber = document.getElementById('car-number').value.trim();
    if (!carNumber) return;
    fetch('/api/car', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({car_number: carNumber})
    })
    .then(res => res.json())
    .then(data => {
        showTip(data.msg);
        if (data.msg === '添加成功') {
            document.getElementById('car-number').value = '';
            loadCarList();
        }
    });
    return false;
}

function deleteCar(carId) {
    if (window.confirm && !confirm('确定要删除该车辆吗？')) return;
    fetch(`/api/car/${carId}`, {method: 'DELETE'})
        .then(res => res.json())
        .then(data => {
            showTip(data.msg);
            loadCarList();
        });
// 审批和历史记录功能入口（UI按钮/命令）
// 可在页面适当位置添加按钮，或通过命令如“查看申请记录”、“审批用车”触发
}


// 页面加载时
window.onload = function() {
    loadCarList();
    switchTab('login');
    // 审批/历史弹窗样式
    const customModalStyle = document.createElement('style');
    customModalStyle.innerHTML = `
    #custom-modal { display:none !important; position:fixed; z-index:9999 !important; left:0; top:0; width:100vw; height:100vh; background:rgba(0,0,0,0.38); align-items:center; justify-content:center; }
    #custom-modal[style*='display: flex'] { display: flex !important; }
    #custom-modal .modal-content { background:#fff; border-radius:14px; padding:32px 28px 24px 28px; box-shadow:0 8px 32px rgba(0,0,0,0.22); min-width:320px; max-width:90vw; max-height:80vh; overflow:auto; }
    #custom-modal h3 { margin-top:0; color:#007bff; }
    #custom-modal button { margin-left:8px; }
    `;
    document.head.appendChild(customModalStyle);
        // 移除所有旧的.tip-div样式，避免冲突
        Array.from(document.querySelectorAll('style')).forEach(s => {
                if (s.innerText.includes('.tip-div')) s.remove();
        });
        // 重新注入.tip-div样式，确保优先级
        const tipStyle = document.createElement('style');
        tipStyle.innerHTML = `
        .tip-div {
            display: none;
            position: fixed;
            left: 50%;
            top: 30px;
            transform: translateX(-50%);
            background: #222;
            color: #fff;
            padding: 12px 32px;
            border-radius: 8px;
            font-size: 16px;
            z-index: 99999;
            opacity: 0;
            transition: opacity 0.4s;
            box-shadow: 0 4px 24px rgba(0,0,0,0.25);
            max-width: 90vw;
            min-width: 120px;
            text-align: center;
            word-break: break-all;
            white-space: pre-line;
            font-weight: bold;
            border: 2px solid #fff;
        }
        `;
        document.head.appendChild(tipStyle);
};

// Tab切换逻辑
function switchTab(tab) {
    document.getElementById('tab-content-login').style.display = (tab === 'login') ? 'block' : 'none';
    document.getElementById('tab-content-register').style.display = (tab === 'register') ? 'block' : 'none';
    document.getElementById('tab-content-chat').style.display = (tab === 'chat') ? 'block' : 'none';
    document.getElementById('tab-login').classList.toggle('active', tab === 'login');
    document.getElementById('tab-register').classList.toggle('active', tab === 'register');
    document.getElementById('tab-chat').classList.toggle('active', tab === 'chat');
}
