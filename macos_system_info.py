#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
macOS 系统信息应用
一个精美的系统信息查看工具，采用 macOS 设计风格

使用方法:
    python3 macos_system_info.py

功能特性:
    - 📊 系统概览：操作系统、内存、运行时间
    - 💻 硬件信息：CPU、GPU、设备序列号
    - 🔧 软件信息：macOS 版本、Python 环境
    - 💾 存储信息：磁盘使用情况（带进度条）
    - 🔋 电池信息：电量状态（带进度条）
    - 🌐 网络信息：IP 地址、DNS、网络硬件
"""

import tkinter as tk
from tkinter import ttk
import platform
import subprocess
import re
from datetime import datetime


class MacOSSystemInfo:
    def __init__(self, root):
        self.root = root
        self.root.title("系统信息")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # 设置 macOS 风格配色
        self.colors = {
            'bg': '#ffffff',
            'sidebar_bg': '#f5f5f7',
            'card_bg': '#ffffff',
            'text_primary': '#1d1d1f',
            'text_secondary': '#6e6e73',
            'accent': '#007aff',
            'accent_hover': '#0056b3',
            'border': '#d2d2d7',
            'success': '#34c759',
            'warning': '#ff9500',
            'error': '#ff3b30'
        }
        
        # 配置样式
        self.setup_styles()
        
        # 主容器
        self.main_frame = tk.Frame(root, bg=self.colors['bg'])
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建侧边栏
        self.create_sidebar()
        
        # 创建内容区域
        self.create_content_area()
        
        # 加载系统信息
        self.load_system_info()
        
    def setup_styles(self):
        """设置 ttk 样式"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # 卡片样式
        style.configure('Card.TFrame', background=self.colors['card_bg'])
        
        # 标签样式
        style.configure('Title.TLabel', 
                       background=self.colors['bg'],
                       foreground=self.colors['text_primary'],
                       font=('SF Pro Display', 24, 'bold'))
        
        style.configure('Subtitle.TLabel',
                       background=self.colors['bg'],
                       foreground=self.colors['text_secondary'],
                       font=('SF Pro Display', 13))
        
        style.configure('Info.TLabel',
                       background=self.colors['card_bg'],
                       foreground=self.colors['text_primary'],
                       font=('SF Pro Text', 13))
        
        style.configure('InfoSecondary.TLabel',
                       background=self.colors['card_bg'],
                       foreground=self.colors['text_secondary'],
                       font=('SF Pro Text', 12))
        
        # 按钮样式
        style.configure('Sidebar.TButton',
                       background=self.colors['sidebar_bg'],
                       foreground=self.colors['text_primary'],
                       font=('SF Pro Text', 13),
                       borderwidth=0,
                       focuscolor='none')
        
        style.map('Sidebar.TButton',
                 background=[('active', '#e8e8ed')])
        
    def create_sidebar(self):
        """创建左侧导航栏"""
        self.sidebar = tk.Frame(
            self.main_frame,
            bg=self.colors['sidebar_bg'],
            width=200
        )
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)
        
        # Logo/标题
        logo_frame = tk.Frame(self.sidebar, bg=self.colors['sidebar_bg'], height=80)
        logo_frame.pack(fill=tk.X)
        logo_frame.pack_propagate(False)
        
        logo_label = tk.Label(
            logo_frame,
            text=" 系统",
            bg=self.colors['sidebar_bg'],
            fg=self.colors['text_primary'],
            font=('SF Pro Display', 18, 'bold')
        )
        logo_label.pack(pady=20)
        
        # 导航按钮
        nav_items = [
            ("📊 概览", "overview"),
            ("💻 硬件", "hardware"),
            ("🔧 软件", "software"),
            ("💾 存储", "storage"),
            ("🔋 电池", "battery"),
            ("🌐 网络", "network")
        ]
        
        self.nav_buttons = {}
        for text, key in nav_items:
            btn = tk.Button(
                self.sidebar,
                text=text,
                bg=self.colors['sidebar_bg'],
                fg=self.colors['text_primary'],
                activebackground='#e8e8ed',
                activeforeground=self.colors['accent'],
                bd=0,
                highlightthickness=0,
                font=('SF Pro Text', 13),
                anchor='w',
                padx=20,
                pady=10,
                cursor='hand2',
                command=lambda k=key: self.show_section(k)
            )
            btn.pack(fill=tk.X)
            self.nav_buttons[key] = btn
        
        # 默认选中概览
        self.nav_buttons['overview'].config(bg='#e8e8ed', fg=self.colors['accent'])
        self.current_section = 'overview'
        
    def create_content_area(self):
        """创建右侧内容区域"""
        self.content_frame = tk.Frame(self.main_frame, bg=self.colors['bg'])
        self.content_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # 创建 canvas 和 scrollbar
        self.canvas = tk.Canvas(
            self.content_frame,
            bg=self.colors['bg'],
            highlightthickness=0
        )
        self.scrollbar = ttk.Scrollbar(
            self.content_frame,
            orient=tk.VERTICAL,
            command=self.canvas.yview
        )
        
        self.scrollable_frame = tk.Frame(self.canvas, bg=self.colors['bg'])
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        
        self.canvas_window = self.canvas.create_window(
            (0, 0),
            window=self.scrollable_frame,
            anchor="nw"
        )
        
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        # 绑定 canvas 大小变化
        self.canvas.bind("<Configure>", self.on_canvas_configure)
        
        # 鼠标滚轮绑定
        self.canvas.bind_all("<MouseWheel>", self.on_mousewheel)
        
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
    def on_canvas_configure(self, event):
        """调整内部 frame 宽度"""
        self.canvas.itemconfig(self.canvas_window, width=event.width)
        
    def on_mousewheel(self, event):
        """鼠标滚轮滚动"""
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
    def load_system_info(self):
        """加载系统信息（初始化时调用）"""
        self.show_overview()
        
    def clear_content(self):
        """清空内容区域"""
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
            
    def show_section(self, section):
        """显示指定部分"""
        # 更新按钮状态
        for key, btn in self.nav_buttons.items():
            if key == section:
                btn.config(bg='#e8e8ed', fg=self.colors['accent'])
            else:
                btn.config(bg=self.colors['sidebar_bg'], fg=self.colors['text_primary'])
        
        self.current_section = section
        self.clear_content()
        
        # 加载对应内容
        if section == 'overview':
            self.show_overview()
        elif section == 'hardware':
            self.show_hardware()
        elif section == 'software':
            self.show_software()
        elif section == 'storage':
            self.show_storage()
        elif section == 'battery':
            self.show_battery()
        elif section == 'network':
            self.show_network()
            
    def create_card(self, parent, title, content_widgets=None, padding=20):
        """创建卡片组件"""
        card = tk.Frame(
            parent,
            bg=self.colors['card_bg'],
            highlightbackground=self.colors['border'],
            highlightthickness=1,
            relief=tk.FLAT
        )
        card.pack(fill=tk.X, padx=padding, pady=10)
        
        if title:
            title_label = tk.Label(
                card,
                text=title,
                bg=self.colors['card_bg'],
                fg=self.colors['text_secondary'],
                font=('SF Pro Text', 11, 'bold'),
                anchor='w'
            )
            title_label.pack(fill=tk.X, padx=15, pady=(15, 5))
        
        return card
        
    def create_info_row(self, parent, label, value, is_last=False):
        """创建信息行"""
        row = tk.Frame(parent, bg=self.colors['card_bg'])
        row.pack(fill=tk.X, padx=15, pady=5)
        
        label_lbl = tk.Label(
            row,
            text=label,
            bg=self.colors['card_bg'],
            fg=self.colors['text_secondary'],
            font=('SF Pro Text', 12),
            width=20,
            anchor='w'
        )
        label_lbl.pack(side=tk.LEFT)
        
        value_lbl = tk.Label(
            row,
            text=value,
            bg=self.colors['card_bg'],
            fg=self.colors['text_primary'],
            font=('SF Pro Text', 12),
            anchor='w'
        )
        value_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        if not is_last:
            separator = tk.Frame(row, bg=self.colors['border'], height=1)
            separator.pack(fill=tk.X, pady=5)
            
    def show_overview(self):
        """显示概览页面"""
        # 标题
        title = tk.Label(
            self.scrollable_frame,
            text="系统概览",
            bg=self.colors['bg'],
            fg=self.colors['text_primary'],
            font=('SF Pro Display', 28, 'bold'),
            anchor='w'
        )
        title.pack(fill=tk.X, padx=30, pady=(30, 10))
        
        subtitle = tk.Label(
            self.scrollable_frame,
            text="查看您的 Mac 基本信息",
            bg=self.colors['bg'],
            fg=self.colors['text_secondary'],
            font=('SF Pro Text', 14),
            anchor='w'
        )
        subtitle.pack(fill=tk.X, padx=30, pady=(0, 20))
        
        # 系统版本卡片
        card = self.create_card(self.scrollable_frame, "系统版本")
        
        os_name = platform.system()
        os_release = platform.release()
        os_version = platform.version()
        machine = platform.machine()
        
        self.create_info_row(card, "操作系统", f"{os_name}")
        self.create_info_row(card, "版本", f"{os_release}")
        self.create_info_row(card, "处理器架构", machine)
        
        # 计算机名称
        try:
            computer_name = subprocess.check_output(
                ['scutil', '--get', 'ComputerName'],
                stderr=subprocess.DEVNULL,
                text=True
            ).strip()
            self.create_info_row(card, "计算机名称", computer_name, is_last=True)
        except:
            self.create_info_row(card, "计算机名称", "未知", is_last=True)
            
        # 内存信息
        card = self.create_card(self.scrollable_frame, "内存")
        
        try:
            mem_info = subprocess.check_output(
                ['sysctl', '-n', 'hw.memsize'],
                stderr=subprocess.DEVNULL,
                text=True
            ).strip()
            mem_gb = int(mem_info) / (1024**3)
            self.create_info_row(card, "总内存", f"{mem_gb:.1f} GB", is_last=True)
        except:
            self.create_info_row(card, "总内存", "未知", is_last=True)
            
        # 启动时间
        card = self.create_card(self.scrollable_frame, "运行时间")
        
        try:
            boot_time = subprocess.check_output(
                ['sysctl', '-n', 'kern.boottime'],
                stderr=subprocess.DEVNULL,
                text=True
            ).strip()
            
            # 解析启动时间
            match = re.search(r'sec = (\d+)', boot_time)
            if match:
                boot_timestamp = int(match.group(1))
                boot_datetime = datetime.fromtimestamp(boot_timestamp)
                uptime = datetime.now() - boot_datetime
                
                days = uptime.days
                hours = uptime.seconds // 3600
                minutes = (uptime.seconds % 3600) // 60
                
                uptime_str = f"{days}天 {hours}小时 {minutes}分钟"
                self.create_info_row(card, "已运行", uptime_str, is_last=True)
                self.create_info_row(card, "启动时间", boot_datetime.strftime('%Y-%m-%d %H:%M:%S'), is_last=True)
        except:
            self.create_info_row(card, "已运行", "未知", is_last=True)
            
    def show_hardware(self):
        """显示硬件信息"""
        title = tk.Label(
            self.scrollable_frame,
            text="硬件信息",
            bg=self.colors['bg'],
            fg=self.colors['text_primary'],
            font=('SF Pro Display', 28, 'bold'),
            anchor='w'
        )
        title.pack(fill=tk.X, padx=30, pady=(30, 10))
        
        # CPU 信息
        card = self.create_card(self.scrollable_frame, "处理器")
        
        try:
            cpu_info = subprocess.check_output(
                ['sysctl', '-n', 'machdep.cpu.brand_string'],
                stderr=subprocess.DEVNULL,
                text=True
            ).strip()
            self.create_info_row(card, "处理器名称", cpu_info)
            
            cpu_cores = subprocess.check_output(
                ['sysctl', '-n', 'hw.physicalcpu'],
                stderr=subprocess.DEVNULL,
                text=True
            ).strip()
            self.create_info_row(card, "物理核心数", cpu_cores)
            
            cpu_threads = subprocess.check_output(
                ['sysctl', '-n', 'hw.logicalcpu'],
                stderr=subprocess.DEVNULL,
                text=True
            ).strip()
            self.create_info_row(card, "逻辑核心数", cpu_threads, is_last=True)
        except Exception as e:
            self.create_info_row(card, "处理器信息", "无法获取", is_last=True)
            
        # GPU 信息
        card = self.create_card(self.scrollable_frame, "图形处理器")
        
        try:
            gpu_info = subprocess.check_output(
                ['system_profiler', 'SPDisplaysDataType'],
                stderr=subprocess.DEVNULL,
                text=True
            )
            
            # 解析 GPU 信息
            for line in gpu_info.split('\n'):
                if 'Chipset Model:' in line:
                    gpu_name = line.split(':')[1].strip()
                    row = tk.Frame(card, bg=self.colors['card_bg'])
                    row.pack(fill=tk.X, padx=15, pady=5)
                    
                    tk.Label(
                        row,
                        text=gpu_name,
                        bg=self.colors['card_bg'],
                        fg=self.colors['text_primary'],
                        font=('SF Pro Text', 12),
                        anchor='w'
                    ).pack(side=tk.LEFT)
        except:
            self.create_info_row(card, "图形处理器", "无法获取", is_last=True)
            
        # 序列号
        card = self.create_card(self.scrollable_frame, "设备信息")
        
        try:
            serial = subprocess.check_output(
                ['system_profiler', 'SPHardwareDataType'],
                stderr=subprocess.DEVNULL,
                text=True
            )
            
            for line in serial.split('\n'):
                if 'Serial Number (system)' in line:
                    serial_num = line.split(':')[1].strip()
                    self.create_info_row(card, "序列号", serial_num, is_last=True)
                    break
        except:
            self.create_info_row(card, "序列号", "无法获取", is_last=True)
            
    def show_software(self):
        """显示软件信息"""
        title = tk.Label(
            self.scrollable_frame,
            text="软件信息",
            bg=self.colors['bg'],
            fg=self.colors['text_primary'],
            font=('SF Pro Display', 28, 'bold'),
            anchor='w'
        )
        title.pack(fill=tk.X, padx=30, pady=(30, 10))
        
        # macOS 版本
        card = self.create_card(self.scrollable_frame, "macOS 版本")
        
        try:
            sw_vers = subprocess.check_output(
                ['sw_vers'],
                stderr=subprocess.DEVNULL,
                text=True
            )
            
            for line in sw_vers.split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    key = key.strip()
                    value = value.strip()
                    
                    if key == 'ProductName':
                        self.create_info_row(card, "产品名称", value)
                    elif key == 'ProductVersion':
                        self.create_info_row(card, "产品版本", value)
                    elif key == 'BuildVersion':
                        self.create_info_row(card, "编译版本", value, is_last=True)
        except:
            self.create_info_row(card, "版本信息", "无法获取", is_last=True)
            
        # Python 环境
        card = self.create_card(self.scrollable_frame, "Python 环境")
        
        self.create_info_row(card, "Python 版本", platform.python_version())
        self.create_info_row(card, "实现", platform.python_implementation())
        
        try:
            python_path = subprocess.check_output(
                ['which', 'python3'],
                stderr=subprocess.DEVNULL,
                text=True
            ).strip()
            self.create_info_row(card, "Python 路径", python_path, is_last=True)
        except:
            self.create_info_row(card, "Python 路径", "未知", is_last=True)
            
        # 已安装应用（示例）
        card = self.create_card(self.scrollable_frame, "系统架构")
        
        self.create_info_row(card, "系统位数", f"{platform.architecture()[0]}")
        self.create_info_row(card, "可执行格式", platform.executable(), is_last=True)
        
    def show_storage(self):
        """显示存储信息"""
        title = tk.Label(
            self.scrollable_frame,
            text="存储信息",
            bg=self.colors['bg'],
            fg=self.colors['text_primary'],
            font=('SF Pro Display', 28, 'bold'),
            anchor='w'
        )
        title.pack(fill=tk.X, padx=30, pady=(30, 10))
        
        try:
            df_output = subprocess.check_output(
                ['df', '-h', '/'],
                stderr=subprocess.DEVNULL,
                text=True
            )
            
            lines = df_output.strip().split('\n')
            if len(lines) > 1:
                parts = lines[1].split()
                if len(parts) >= 5:
                    total = parts[1]
                    used = parts[2]
                    available = parts[3]
                    percent = parts[4]
                    
                    card = self.create_card(self.scrollable_frame, "主硬盘 (/)")
                    self.create_info_row(card, "总容量", total)
                    self.create_info_row(card, "已使用", used)
                    self.create_info_row(card, "可用空间", available)
                    self.create_info_row(card, "使用率", percent, is_last=True)
                    
                    # 进度条
                    progress_frame = tk.Frame(card, bg=self.colors['card_bg'])
                    progress_frame.pack(fill=tk.X, padx=15, pady=10)
                    
                    try:
                        usage_percent = int(percent.replace('%', ''))
                        progress_width = min(usage_percent / 100 * 400, 400)
                        
                        # 背景
                        bg_canvas = tk.Canvas(
                            progress_frame,
                            bg=self.colors['card_bg'],
                            highlightthickness=0,
                            height=8,
                            width=400
                        )
                        bg_canvas.pack()
                        
                        # 背景圆角矩形
                        bg_canvas.create_rounded_rect(
                            0, 0, 400, 8, 4,
                            fill='#e8e8ed',
                            outline=''
                        )
                        
                        # 进度颜色
                        if usage_percent < 70:
                            progress_color = self.colors['success']
                        elif usage_percent < 90:
                            progress_color = self.colors['warning']
                        else:
                            progress_color = self.colors['error']
                            
                        # 进度条
                        progress_canvas = tk.Canvas(
                            progress_frame,
                            bg=self.colors['card_bg'],
                            highlightthickness=0,
                            height=8,
                            width=int(progress_width)
                        )
                        progress_canvas.place(y=0)
                        
                        progress_canvas.create_rounded_rect(
                            0, 0, int(progress_width), 8, 4,
                            fill=progress_color,
                            outline=''
                        )
                    except:
                        pass
                        
        except Exception as e:
            card = self.create_card(self.scrollable_frame, "存储信息")
            self.create_info_row(card, "状态", "无法获取存储信息", is_last=True)
            
    def show_battery(self):
        """显示电池信息"""
        title = tk.Label(
            self.scrollable_frame,
            text="电池信息",
            bg=self.colors['bg'],
            fg=self.colors['text_primary'],
            font=('SF Pro Display', 28, 'bold'),
            anchor='w'
        )
        title.pack(fill=tk.X, padx=30, pady=(30, 10))
        
        try:
            battery_info = subprocess.check_output(
                ['pmset', '-g', 'batt'],
                stderr=subprocess.DEVNULL,
                text=True
            )
            
            card = self.create_card(self.scrollable_frame, "电池状态")
            
            # 解析电池信息
            for line in battery_info.split('\n'):
                if 'InternalBattery' in line or 'now drawing' in line:
                    # 提取百分比
                    match = re.search(r'(\d+)%', line)
                    if match:
                        percentage = match.group(1)
                        
                        # 电量状态
                        if 'charging' in line.lower():
                            status = "充电中"
                            status_color = self.colors['success']
                        elif 'discharging' in line.lower():
                            status = "放电中"
                            status_color = self.colors['text_primary']
                        else:
                            status = "已充满"
                            status_color = self.colors['success']
                            
                        self.create_info_row(card, "当前电量", f"{percentage}%")
                        self.create_info_row(card, "状态", status, is_last=True)
                        
                        # 进度条
                        progress_frame = tk.Frame(card, bg=self.colors['card_bg'])
                        progress_frame.pack(fill=tk.X, padx=15, pady=10)
                        
                        progress_width = min(int(percentage) / 100 * 400, 400)
                        
                        # 背景
                        bg_canvas = tk.Canvas(
                            progress_frame,
                            bg=self.colors['card_bg'],
                            highlightthickness=0,
                            height=10,
                            width=400
                        )
                        bg_canvas.pack()
                        
                        # 背景
                        bg_canvas.create_rectangle(
                            0, 0, 400, 10,
                            fill='#e8e8ed',
                            outline=''
                        )
                        
                        # 进度条颜色
                        pct = int(percentage)
                        if pct > 80:
                            progress_color = self.colors['success']
                        elif pct > 20:
                            progress_color = self.colors['warning']
                        else:
                            progress_color = self.colors['error']
                            
                        # 进度条
                        progress_canvas = tk.Canvas(
                            progress_frame,
                            bg=self.colors['card_bg'],
                            highlightthickness=0,
                            height=10,
                            width=int(progress_width)
                        )
                        progress_canvas.place(y=0)
                        
                        progress_canvas.create_rectangle(
                            0, 0, int(progress_width), 10,
                            fill=progress_color,
                            outline=''
                        )
                        
                        # 百分比标签
                        pct_label = tk.Label(
                            progress_frame,
                            text=f"{percentage}%",
                            bg=self.colors['card_bg'],
                            fg=self.colors['text_primary'],
                            font=('SF Pro Text', 11, 'bold')
                        )
                        pct_label.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
                        
                        break
                        
            # 电源适配器信息
            try:
                pmset_info = subprocess.check_output(
                    ['pmset', '-g'],
                    stderr=subprocess.DEVNULL,
                    text=True
                )
                
                card2 = self.create_card(self.scrollable_frame, "电源设置")
                
                for line in pmset_info.split('\n'):
                    if 'AC Power' in line:
                        if '1' in line:
                            self.create_info_row(card2, "电源状态", "连接电源", is_last=True)
                        else:
                            self.create_info_row(card2, "电源状态", "电池供电", is_last=True)
                        break
            except:
                pass
                
        except Exception as e:
            card = self.create_card(self.scrollable_frame, "电池信息")
            self.create_info_row(card, "状态", "无法获取电池信息（可能是台式机）", is_last=True)
            
    def show_network(self):
        """显示网络信息"""
        title = tk.Label(
            self.scrollable_frame,
            text="网络信息",
            bg=self.colors['bg'],
            fg=self.colors['text_primary'],
            font=('SF Pro Display', 28, 'bold'),
            anchor='w'
        )
        title.pack(fill=tk.X, padx=30, pady=(30, 10))
        
        # IP 地址
        card = self.create_card(self.scrollable_frame, "IP 地址")
        
        try:
            # 获取所有网络接口
            ifconfig_output = subprocess.check_output(
                ['ifconfig'],
                stderr=subprocess.DEVNULL,
                text=True
            )
            
            interfaces = {}
            current_interface = None
            
            for line in ifconfig_output.split('\n'):
                if line and not line.startswith('\t'):
                    # 新的接口
                    match = re.match(r'^(\w+[\d]*):', line)
                    if match:
                        current_interface = match.group(1)
                        interfaces[current_interface] = []
                elif current_interface and 'inet ' in line:
                    # IPv4 地址
                    match = re.search(r'inet (\d+\.\d+\.\d+\.\d+)', line)
                    if match:
                        ip = match.group(1)
                        if ip != '127.0.0.1':
                            interfaces[current_interface].append(('IPv4', ip))
                elif current_interface and 'inet6' in line:
                    # IPv6 地址
                    match = re.search(r'inet6 ([\w:]+)', line)
                    if match:
                        ip6 = match.group(1)
                        if ip6 != '::1':
                            interfaces[current_interface].append(('IPv6', ip6))
            
            # 显示非空接口
            for iface, addresses in interfaces.items():
                if addresses and iface not in ['lo', 'lo0']:
                    self.create_info_row(card, f"{iface}", ', '.join([addr[1] for addr in addresses]))
                    
            if not any(interfaces.values()):
                self.create_info_row(card, "状态", "未检测到网络连接", is_last=True)
                
        except Exception as e:
            self.create_info_row(card, "状态", "无法获取网络信息", is_last=True)
            
        # DNS 信息
        card = self.create_card(self.scrollable_frame, "DNS 服务器")
        
        try:
            dns_output = subprocess.check_output(
                ['scutil', '--dns'],
                stderr=subprocess.DEVNULL,
                text=True
            )
            
            dns_servers = []
            for line in dns_output.split('\n'):
                if 'nameserver' in line:
                    match = re.search(r'nameserver\[?\d*\]? : ([\d\.]+)', line)
                    if match:
                        dns_servers.append(match.group(1))
                        
            if dns_servers:
                for i, dns in enumerate(dns_servers[:3], 1):
                    self.create_info_row(card, f"DNS {i}", dns)
                if len(dns_servers) > 0:
                    # 移除最后一个分隔线
                    pass
            else:
                self.create_info_row(card, "状态", "未配置 DNS", is_last=True)
                
        except:
            self.create_info_row(card, "状态", "无法获取 DNS 信息", is_last=True)
            
        # 网络硬件
        card = self.create_card(self.scrollable_frame, "网络硬件")
        
        try:
            network_services = subprocess.check_output(
                ['networksetup', '-listallhardwareports'],
                stderr=subprocess.DEVNULL,
                text=True
            )
            
            current_port = None
            current_device = None
            
            for line in network_services.split('\n'):
                if 'Hardware Port:' in line:
                    current_port = line.split(':')[1].strip()
                elif 'Device:' in line:
                    current_device = line.split(':')[1].strip()
                    if current_port and current_device:
                        row = tk.Frame(card, bg=self.colors['card_bg'])
                        row.pack(fill=tk.X, padx=15, pady=5)
                        
                        tk.Label(
                            row,
                            text=f"{current_port} ({current_device})",
                            bg=self.colors['card_bg'],
                            fg=self.colors['text_primary'],
                            font=('SF Pro Text', 12),
                            anchor='w'
                        ).pack(side=tk.LEFT)
                        
                        current_port = None
                        current_device = None
                        
        except:
            self.create_info_row(card, "状态", "无法获取网络硬件信息", is_last=True)


def main():
    root = tk.Tk()
    
    # 尝试设置 macOS 外观
    try:
        # macOS specific settings
        root.tk.call('tk::mac::useCompatibilityMetrics', 0)
    except:
        pass
    
    app = MacOSSystemInfo(root)
    root.mainloop()


if __name__ == "__main__":
    main()
