import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import requests

class CarApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("用车管理系统（桌面版）")
        self.geometry("500x400")
        self.current_user = None
        self.create_widgets()

    def create_widgets(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # 登录页
        self.login_frame = tk.Frame(self.notebook)
        self.notebook.add(self.login_frame, text="登录")
        tk.Label(self.login_frame, text="用户名").pack(pady=5)
        self.login_username = tk.Entry(self.login_frame)
        self.login_username.pack(pady=5)
        tk.Label(self.login_frame, text="密码").pack(pady=5)
        self.login_password = tk.Entry(self.login_frame, show="*")
        self.login_password.pack(pady=5)
        tk.Button(self.login_frame, text="登录", command=self.login).pack(pady=10)
        tk.Button(self.login_frame, text="注册", command=lambda: self.notebook.select(self.register_frame)).pack()

        # 注册页
        self.register_frame = tk.Frame(self.notebook)
        self.notebook.add(self.register_frame, text="注册")
        tk.Label(self.register_frame, text="用户名").pack(pady=5)
        self.register_username = tk.Entry(self.register_frame)
        self.register_username.pack(pady=5)
        tk.Label(self.register_frame, text="密码").pack(pady=5)
        self.register_password = tk.Entry(self.register_frame, show="*")
        self.register_password.pack(pady=5)
        tk.Button(self.register_frame, text="注册", command=self.register).pack(pady=10)
        tk.Button(self.register_frame, text="返回登录", command=lambda: self.notebook.select(self.login_frame)).pack()

        # 聊天/操作页
        self.chat_frame = tk.Frame(self.notebook)
        self.notebook.add(self.chat_frame, text="操作")
        self.user_info = tk.Label(self.chat_frame, text="未登录")
        self.user_info.pack(pady=5)
        self.chat_box = tk.Text(self.chat_frame, height=10, state=tk.DISABLED)
        self.chat_box.pack(fill=tk.X, padx=10, pady=5)
        self.user_input = tk.Entry(self.chat_frame)
        self.user_input.pack(fill=tk.X, padx=10)
        self.user_input.bind('<Return>', lambda e: self.send_message())
        tk.Button(self.chat_frame, text="发送", command=self.send_message).pack(pady=5)
        tk.Button(self.chat_frame, text="查看车辆", command=self.load_cars).pack(pady=2)
        tk.Button(self.chat_frame, text="申请用车", command=self.request_car).pack(pady=2)
        tk.Button(self.chat_frame, text="申请历史", command=self.show_history).pack(pady=2)
        tk.Button(self.chat_frame, text="审批用车", command=self.show_approve_list).pack(pady=2)
        self.car_list = tk.Listbox(self.chat_frame)
        self.car_list.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

    def login(self):
        username = self.login_username.get().strip()
        password = self.login_password.get().strip()
        if not username or not password:
            messagebox.showwarning("提示", "请输入用户名和密码")
            return
        try:
            r = requests.post('http://127.0.0.1:5000/api/login', json={'username': username, 'password': password})
            data = r.json()
            if r.status_code == 200:
                self.current_user = {'username': username, 'user_id': data['user_id']}
                self.user_info.config(text=f"当前用户：{username}")
                self.append_message(f"登录成功，欢迎 {username}")
                self.notebook.select(self.chat_frame)
            else:
                messagebox.showerror("登录失败", data.get('msg', '未知错误'))
        except Exception as e:
            messagebox.showerror("错误", str(e))

    def register(self):
        username = self.register_username.get().strip()
        password = self.register_password.get().strip()
        if not username or not password:
            messagebox.showwarning("提示", "请输入用户名和密码")
            return
        try:
            r = requests.post('http://127.0.0.1:5000/api/register', json={'username': username, 'password': password})
            data = r.json()
            if r.status_code == 200:
                messagebox.showinfo("注册成功", "请登录")
                self.notebook.select(self.login_frame)
            else:
                messagebox.showerror("注册失败", data.get('msg', '未知错误'))
        except Exception as e:
            messagebox.showerror("错误", str(e))

    def append_message(self, msg):
        self.chat_box.config(state=tk.NORMAL)
        self.chat_box.insert(tk.END, msg + '\n')
        self.chat_box.config(state=tk.DISABLED)
        self.chat_box.see(tk.END)

    def send_message(self):
        msg = self.user_input.get().strip()
        if not msg:
            return
        self.append_message(f"你：{msg}")
        self.user_input.delete(0, tk.END)
        if not self.current_user:
            self.append_message("请先登录！")
            self.notebook.select(self.login_frame)
            return
        if msg.startswith('申请用车'):
            car_id = ''.join(filter(str.isdigit, msg))
            if not car_id:
                self.append_message('请输入正确的车辆编号')
                return
            self.request_car(car_id)
        elif msg == '查看车辆':
            self.load_cars()
        else:
            self.append_message('支持命令：\n1. 申请用车 车辆编号\n2. 查看车辆')

    def load_cars(self):
        try:
            r = requests.get('http://127.0.0.1:5000/api/cars')
            cars = r.json()
            self.car_list.delete(0, tk.END)
            if not cars:
                self.append_message('暂无车辆信息')
            else:
                self.append_message('车辆列表：')
                for car in cars:
                    info = f"编号:{car['id']} 车牌:{car['car_number']} 状态:{car['status']}"
                    if car.get('applicant'):
                        info += f" 申请人:{car['applicant']}"
                    self.append_message(info)
                    self.car_list.insert(tk.END, info)
        except Exception as e:
            self.append_message(f"获取车辆失败：{e}")

    def request_car(self, car_id=None):
        if not self.current_user:
            self.append_message('请先登录！')
            return
        if not car_id:
            car_id = simpledialog.askstring("申请用车", "请输入车辆编号：")
        if not car_id:
            return
        try:
            r = requests.post('http://127.0.0.1:5000/api/request', json={
                'user_id': self.current_user['user_id'],
                'car_id': car_id,
                'request_time': ''
            })
            data = r.json()
            self.append_message(data.get('msg', ''))
        except Exception as e:
            self.append_message(f"申请失败：{e}")

    def show_history(self):
        if not self.current_user:
            self.append_message('请先登录！')
            return
        try:
            r = requests.get(f"http://127.0.0.1:5000/api/history?user_id={self.current_user['user_id']}")
            history = r.json()
            if not history:
                self.append_message('暂无申请记录')
            else:
                for h in history:
                    self.append_message(f"车辆:{h['car_number']} 时间:{h['request_time']} 状态:{h['status']}")
        except Exception as e:
            self.append_message(f"获取历史失败：{e}")

    def show_approve_list(self):
        try:
            r = requests.get('http://127.0.0.1:5000/api/approve-list')
            lst = r.json()
            if not lst:
                self.append_message('暂无待审批申请')
            else:
                for item in lst:
                    info = f"车辆:{item['car_number']} 申请人:{item['username']} 时间:{item['request_time']}"
                    self.append_message(info)
                    if messagebox.askyesno("审批用车", info + "\n是否通过？"):
                        self.approve_request(item['id'], 'approved')
                    else:
                        self.approve_request(item['id'], 'rejected')
        except Exception as e:
            self.append_message(f"获取审批列表失败：{e}")

    def approve_request(self, req_id, status):
        try:
            r = requests.post('http://127.0.0.1:5000/api/approve', json={'id': req_id, 'status': status})
            data = r.json()
            self.append_message(data.get('msg', ''))
        except Exception as e:
            self.append_message(f"审批失败：{e}")

if __name__ == '__main__':
    app = CarApp()
    app.mainloop()
