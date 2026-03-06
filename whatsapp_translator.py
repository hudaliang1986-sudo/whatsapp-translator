# -*- coding: utf-8 -*-
"""
WhatsApp Translator Assistant
多引擎翻译助手 - Google + DeepL + 智能回复

版本: 1.0.0
GitHub: https://github.com/你的用户名/whatsapp-translator
"""

# 版本信息
VERSION = "1.0.0"
GITHUB_REPO = "hudaliang1986-sudo/whatsapp-translator"  # GitHub仓库

import tkinter as tk
"""
WhatsApp Translator Assistant
多引擎翻译助手 - Google + DeepL + 智能回复
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
import urllib.request
import urllib.parse
import json as json_lib
import hashlib
import random
from pathlib import Path

# 尝试导入OpenAI
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False


# 支持的语言
LANGUAGES = {
    "英语": "en",
    "中文": "zh-CN",
    "日语": "ja",
    "韩语": "ko",
    "法语": "fr",
    "德语": "de",
    "西班牙语": "es",
    "葡萄牙语": "pt",
    "俄语": "ru",
    "阿拉伯语": "ar"
}

# 支持的翻译引擎
TRANSLATORS = {
    "Google (MyMemory)": "google",
    "DeepL": "deepl",
    "Google (官方)": "google_official"
}


class WhatsAppTranslator:
    def __init__(self, root):
        self.root = root
        self.root.title("WhatsApp 多引擎翻译")
        self.root.geometry("750x980")
        self.root.resizable(True, True)
        
        # 配色方案
        self.colors = {
            'bg': '#1E1E1E',
            'input_bg': '#2D2D2D',
            'whatsapp_green': '#25D366',
            'whatsapp_dark': '#128C7E',
            'google_blue': '#4285F4',
            'deepl_red': '#0F2B46',
            'text': '#FFFFFF',
            'text_secondary': '#AAAAAA',
            'border': '#3D3D3D'
        }
        
        self.root.configure(bg=self.colors['bg'])
        
        # 加载配置
        self.config = self.load_config()
        
        # 设置UI
        self.setup_ui()
        
    def load_config(self):
        """加载配置文件"""
        config_path = Path(__file__).parent / "config.json"
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            "api_key": "", 
            "model": "gpt-3.5-turbo", 
            "target_lang": "英语",
            "translator": "Google (MyMemory)",
            "deepl_api_key": ""
        }
    
    def save_config(self):
        """保存配置文件"""
        config_path = Path(__file__).parent / "config.json"
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
    
    def setup_ui(self):
        """设置UI组件"""
        # 标题
        title_frame = tk.Frame(self.root, bg=self.colors['bg'])
        title_frame.pack(fill=tk.X, padx=20, pady=(20, 10))
        
        title_label = tk.Label(
            title_frame,
            text="WhatsApp 多引擎翻译助手",
            font=("Microsoft YaHei", 18, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['whatsapp_green']
        )
        title_label.pack(side=tk.LEFT)
        
        # 设置按钮
        settings_btn = tk.Button(
            title_frame,
            text="设置",
            font=("Microsoft YaHei", 10),
            bg=self.colors['input_bg'],
            fg=self.colors['text'],
            bd=0,
            padx=10,
            pady=5,
            cursor="hand2",
            command=self.open_settings
        )
        settings_btn.pack(side=tk.RIGHT)
        
        # 语言和翻译引擎选择
        options_frame = tk.Frame(self.root, bg=self.colors['bg'])
        options_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        # 目标语言
        tk.Label(
            options_frame,
            text="目标语言:",
            font=("Microsoft YaHei", 11),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).pack(side=tk.LEFT)
        
        self.lang_var = tk.StringVar(value=self.config.get("target_lang", "英语"))
        self.lang_combo = ttk.Combobox(
            options_frame,
            textvariable=self.lang_var,
            values=list(LANGUAGES.keys()),
            state="readonly",
            width=10
        )
        self.lang_combo.pack(side=tk.LEFT, padx=(5, 20))
        self.lang_combo.bind("<<ComboboxSelected>>", self.on_lang_change)
        
        # 翻译引擎选择
        tk.Label(
            options_frame,
            text="翻译引擎:",
            font=("Microsoft YaHei", 11),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).pack(side=tk.LEFT)
        
        self.translator_var = tk.StringVar(value=self.config.get("translator", "Google (MyMemory)"))
        self.translator_combo = ttk.Combobox(
            options_frame,
            textvariable=self.translator_var,
            values=list(TRANSLATORS.keys()),
            state="readonly",
            width=15
        )
        self.translator_combo.pack(side=tk.LEFT, padx=(5, 20))
        self.translator_combo.bind("<<ComboboxSelected>>", self.on_translator_change)
        
        # 读取WhatsApp按钮
        read_btn = tk.Button(
            options_frame,
            text="读取对话",
            font=("Microsoft YaHei", 10),
            bg=self.colors['whatsapp_dark'],
            fg=self.colors['text'],
            bd=0,
            padx=15,
            pady=8,
            cursor="hand2",
            command=self.read_from_clipboard
        )
        read_btn.pack(side=tk.RIGHT)
        
        # 输入区域
        input_frame = tk.Frame(self.root, bg=self.colors['bg'])
        input_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # 输入标签
        tk.Label(
            input_frame,
            text="输入要翻译的内容:",
            font=("Microsoft YaHei", 11),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).pack(anchor=tk.W, pady=(0, 5))
        
        # 中文输入框
        self.input_text = tk.Text(
            input_frame,
            height=5,
            font=("Microsoft YaHei", 12),
            bg=self.colors['input_bg'],
            fg=self.colors['text'],
            bd=0,
            padx=15,
            pady=10,
            insertbackground=self.colors['text']
        )
        self.input_text.pack(fill=tk.X, pady=(0, 10))
        
        # 上下文输入
        tk.Label(
            input_frame,
            text="对话上下文 (可选):",
            font=("Microsoft YaHei", 11),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).pack(anchor=tk.W, pady=(5, 5))
        
        self.context_entry = tk.Entry(
            input_frame,
            font=("Microsoft YaHei", 11),
            bg=self.colors['input_bg'],
            fg=self.colors['text'],
            bd=0,
            highlightthickness=1,
            highlightcolor=self.colors['whatsapp_green'],
            highlightbackground=self.colors['border']
        )
        self.context_entry.pack(fill=tk.X, ipady=6)
        
        # 按钮区
        btn_frame = tk.Frame(self.root, bg=self.colors['bg'])
        btn_frame.pack(fill=tk.X, padx=20, pady=15)
        
        # 翻译按钮
        translate_btn = tk.Button(
            btn_frame,
            text="翻译",
            font=("Microsoft YaHei", 12, "bold"),
            bg=self.colors['whatsapp_green'],
            fg=self.colors['text'],
            bd=0,
            padx=30,
            pady=10,
            cursor="hand2",
            command=self.translate_all
        )
        translate_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # 清空按钮
        clear_btn = tk.Button(
            btn_frame,
            text="清空",
            font=("Microsoft YaHei", 11),
            bg=self.colors['input_bg'],
            fg=self.colors['text_secondary'],
            bd=0,
            padx=20,
            pady=10,
            cursor="hand2",
            command=self.clear_all
        )
        clear_btn.pack(side=tk.LEFT)
        
        # 分隔线
        separator = ttk.Separator(self.root, orient='horizontal')
        separator.pack(fill=tk.X, padx=20, pady=10)
        
        # 输出区域 - 翻译1 (Google)
        output1_frame = tk.Frame(self.root, bg=self.colors['bg'])
        output1_frame.pack(fill=tk.X, padx=20, pady=5)
        
        # Google翻译标题 + 状态
        google_header = tk.Frame(output1_frame, bg=self.colors['bg'])
        google_header.pack(fill=tk.X)
        
        tk.Label(
            google_header,
            text="翻译结果 1 (Google - 免费):",
            font=("Microsoft YaHei", 11, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['google_blue']
        ).pack(side=tk.LEFT)
        
        self.google_status = tk.Label(
            google_header,
            text="✓ 可用",
            font=("Microsoft YaHei", 9),
            bg=self.colors['bg'],
            fg=self.colors['whatsapp_green']
        )
        self.google_status.pack(side=tk.RIGHT)
        output1_frame = tk.Frame(self.root, bg=self.colors['bg'])
        output1_frame.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Label(
            output1_frame,
            text="翻译结果 1 (Google):",
            font=("Microsoft YaHei", 11, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['google_blue']
        ).pack(anchor=tk.W)
        
        self.google_output = tk.Text(
            output1_frame,
            height=4,
            font=("Arial", 11),
            bg=self.colors['input_bg'],
            fg=self.colors['text'],
            bd=0,
            padx=15,
            pady=10,
            insertbackground=self.colors['text']
        )
        self.google_output.pack(fill=tk.X, pady=(5, 5))
        
        # 复制按钮
        copy_google_btn = tk.Button(
            output1_frame,
            text="复制",
            font=("Microsoft YaHei", 9),
            bg=self.colors['input_bg'],
            fg=self.colors['text_secondary'],
            bd=0,
            padx=12,
            pady=3,
            cursor="hand2",
            command=lambda: self.copy_to_clipboard(self.google_output, "翻译1")
        )
        copy_google_btn.pack(anchor=tk.E)
        
        # 输出区域 - 翻译2 (百度/DeepL)
        output2_frame = tk.Frame(self.root, bg=self.colors['bg'])
        output2_frame.pack(fill=tk.X, padx=20, pady=5)
        
        # 翻译2标题 + 状态
        translator2_header = tk.Frame(output2_frame, bg=self.colors['bg'])
        translator2_header.pack(fill=tk.X)
        
        # 根据配置显示不同标题
        if self.config.get("baidu_appid") and self.config.get("baidu_secret"):
            translator2_text = "翻译结果 2 (百度翻译):"
            translator2_color = '#2932E1'
        elif self.config.get("deepl_api_key"):
            translator2_text = "翻译结果 2 (DeepL):"
            translator2_color = self.colors['deepl_red']
        else:
            translator2_text = "翻译结果 2 (需配置API):"
            translator2_color = self.colors['text_secondary']
        
        tk.Label(
            translator2_header,
            text=translator2_text,
            font=("Microsoft YaHei", 11, "bold"),
            bg=self.colors['bg'],
            fg=translator2_color
        ).pack(side=tk.LEFT)
        
        self.translator2_status = tk.Label(
            translator2_header,
            text="未配置",
            font=("Microsoft YaHei", 9),
            bg=self.colors['bg'],
            fg=self.colors['text_secondary']
        )
        self.translator2_status.pack(side=tk.RIGHT)
        
        # 更新状态显示
        if self.config.get("baidu_appid") and self.config.get("baidu_secret"):
            self.translator2_status.config(text="✓ 百度已配置", fg=self.colors['whatsapp_green'])
        elif self.config.get("deepl_api_key"):
            self.translator2_status.config(text="✓ DeepL已配置", fg=self.colors['whatsapp_green'])
        output2_frame = tk.Frame(self.root, bg=self.colors['bg'])
        output2_frame.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Label(
            output2_frame,
            text="翻译结果 2 (备用):"
            font=("Microsoft YaHei", 11, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['deepl_red']
        ).pack(anchor=tk.W)
        
        self.deepl_output = tk.Text(
            output2_frame,
            height=4,
            font=("Arial", 11),
            bg=self.colors['input_bg'],
            fg=self.colors['text'],
            bd=0,
            padx=15,
            pady=10,
            insertbackground=self.colors['text']
        )
        self.deepl_output.pack(fill=tk.X, pady=(5, 5))
        
        # 复制按钮
        copy_deepl_btn = tk.Button(
            output2_frame,
            text="复制",
            font=("Microsoft YaHei", 9),
            bg=self.colors['input_bg'],
            fg=self.colors['text_secondary'],
            bd=0,
            padx=12,
            pady=3,
            cursor="hand2",
            command=lambda: self.copy_to_clipboard(self.deepl_output, "DeepL翻译")
        )
        copy_deepl_btn.pack(anchor=tk.E)
        
        # 分隔线
        separator2 = ttk.Separator(self.root, orient='horizontal')
        separator2.pack(fill=tk.X, padx=20, pady=10)
        
        # 优化回复
        reply_frame = tk.Frame(self.root, bg=self.colors['bg'])
        reply_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
        
        tk.Label(
            reply_frame,
            text="智能优化回复:",
            font=("Microsoft YaHei", 11, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['whatsapp_green']
        ).pack(anchor=tk.W)
        
        self.reply_text = tk.Text(
            reply_frame,
            height=4,
            font=("Arial", 11),
            bg=self.colors['input_bg'],
            fg=self.colors['text'],
            bd=0,
            padx=15,
            pady=10,
            insertbackground=self.colors['text']
        )
        self.reply_text.pack(fill=tk.BOTH, expand=True, pady=(5, 5))
        
        # 复制回复按钮
        copy_reply_btn = tk.Button(
            reply_frame,
            text="复制回复",
            font=("Microsoft YaHei", 9),
            bg=self.colors['input_bg'],
            fg=self.colors['text_secondary'],
            bd=0,
            padx=12,
            pady=3,
            cursor="hand2",
            command=lambda: self.copy_to_clipboard(self.reply_text, "回复")
        )
        copy_reply_btn.pack(anchor=tk.E)
        
        # 状态栏
        status_frame = tk.Frame(self.root, bg=self.colors['bg'])
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=20, pady=10)
        
        self.status_label = tk.Label(
            status_frame,
            text="就绪 - 选择翻译引擎后点击翻译",
            font=("Microsoft YaHei", 9),
            bg=self.colors['bg'],
            fg=self.colors['text_secondary'],
            anchor=tk.W
        )
        self.status_label.pack(side=tk.LEFT)
        
        # 版本信息
        version_label = tk.Label(
            status_frame,
            text=f"v{VERSION}",
            font=("Microsoft YaHei", 8),
            bg=self.colors['bg'],
            fg=self.colors['text_secondary']
        )
        version_label.pack(side=tk.RIGHT)
        
        # 检查更新
        self.check_update()
        self.status_label = tk.Label(
            self.root,
            text="就绪 - 选择翻译引擎后点击翻译",
            font=("Microsoft YaHei", 9),
            bg=self.colors['bg'],
            fg=self.colors['text_secondary'],
            anchor=tk.W,
            padx=20,
            pady=10
        )
        self.status_label.pack(fill=tk.X, side=tk.BOTTOM)
    
    def check_update(self):
        """检查更新"""
        try:
            import threading
            
            def check():
                try:
                    # 从GitHub获取最新版本
                    url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
                    req = urllib.request.Request(url)
                    req.add_header('User-Agent', 'WhatsApp-Translator')
                    
                    with urllib.request.urlopen(req, timeout=10) as response:
                        data = json_lib.loads(response.read().decode('utf-8'))
                        latest_version = data.get('tag_name', '').replace('v', '')
                        
                        if latest_version and latest_version != VERSION:
                            self.root.after(0, lambda: self.status_label.config(
                                text=f"有可用更新: v{latest_version} (当前: v{VERSION})",
                                fg='#FFA500'
                            ))
                except:
                    pass  # 静默失败，不影响正常使用
            
            thread = threading.Thread(target=check, daemon=True)
            thread.start()
        except:
            pass
    
    def on_lang_change(self, event=None):
        self.status_label.pack(fill=tk.X, side=tk.BOTTOM)
    
    def on_lang_change(self, event=None):
        """语言改变时保存配置"""
        self.config["target_lang"] = self.lang_var.get()
        self.save_config()
    
    def on_translator_change(self, event=None):
        """翻译引擎改变时保存配置"""
        self.config["translator"] = self.translator_var.get()
        self.save_config()
        self.status_label.config(text=f"已切换到: {self.translator_var.get()}")
    
    def read_from_clipboard(self):
        """从剪贴板读取内容"""
        try:
            clipboard_text = self.root.clipboard_get()
            if clipboard_text and len(clipboard_text) > 0:
                self.input_text.delete("1.0", tk.END)
                self.input_text.insert("1.0", clipboard_text)
                self.status_label.config(text="已从剪贴板读取内容")
            else:
                self.status_label.config(text="剪贴板为空，请先复制内容")
        except:
            self.status_label.config(text="请复制内容后粘贴到输入框")
    
    def translate_all(self):
        """翻译所有引擎"""
        text = self.input_text.get("1.0", tk.END).strip()
        
        if not text:
            messagebox.showwarning("提示", "请输入要翻译的内容")
            return
        
        # 翻译1 - Google (免费)
        self.status_label.config(text="正在翻译...")
        self.translate_google(text)
        
        # 翻译2 - 检查是否配置了百度或DeepL
        has_baidu = bool(self.config.get("baidu_appid") and self.config.get("baidu_secret"))
        has_deepl = bool(self.config.get("deepl_api_key"))
        
        if has_baidu or has_deepl:
            self.translate_deepl(text)
        else:
            self.deepl_output.delete("1.0", tk.END)
            self.deepl_output.insert("1.0", "请在设置中配置百度翻译API或DeepL API\n申请地址: 设置 -> 百度/DeepL API")
        
        # 智能回复
        if self.config.get("api_key"):
            google_result = self.google_output.get("1.0", tk.END).strip()
            self.generate_reply(text, google_result)
        else:
            self.reply_text.delete("1.0", tk.END)
            self.reply_text.insert("1.0", "请在设置中配置OpenAI API Key以启用智能回复\n获取: https://platform.openai.com/api-keys")
        """翻译所有引擎"""
        text = self.input_text.get("1.0", tk.END).strip()
        
        if not text:
            messagebox.showwarning("提示", "请输入要翻译的内容")
            return
        
        # 翻译1 - Google
        self.status_label.config(text="正在翻译...")
        self.translate_google(text)
        
        # 翻译2 - DeepL
        self.translate_deepl(text)
        
        # 智能回复
        if self.config.get("api_key"):
            google_result = self.google_output.get("1.0", tk.END).strip()
            self.generate_reply(text, google_result)
        else:
            self.reply_text.delete("1.0", tk.END)
            self.reply_text.insert("1.0", "配置OpenAI API Key以启用智能回复功能\n获取: https://platform.openai.com/api-keys")
    
    def translate_google(self, text):
        """Google翻译 (使用MyMemory免费API)"""
        try:
            target_lang = LANGUAGES.get(self.lang_var.get(), "en")
            
            url = "https://api.mymemory.translated.net/get"
            params = urllib.parse.urlencode({
                'q': text,
                'langpair': f'zh-CN|{target_lang}'
            })
            
            full_url = f"{url}?{params}"
            req = urllib.request.Request(full_url)
            req.add_header('User-Agent', 'Mozilla/5.0')
            
            with urllib.request.urlopen(req, timeout=15) as response:
                data = json_lib.loads(response.read().decode('utf-8'))
            
            if data.get('responseStatus') == 200:
                result = data.get('responseData', {}).get('translatedText', '')
            else:
                result = "翻译失败"
            
            self.google_output.delete("1.0", tk.END)
            self.google_output.insert("1.0", result)
            self.status_label.config(text="翻译完成")
            
        except Exception as e:
            self.google_output.delete("1.0", tk.END)
            self.google_output.insert("1.0", f"Google翻译失败: {str(e)}")
    
    def translate_deepl(self, text):
        """备用翻译 - 使用Google官方API"""
        try:
            target_lang = LANGUAGES.get(self.lang_var.get(), "en")
            
            # 方法1: Google官方翻译
            try:
                url = "https://translate.googleapis.com/translate_a/single"
                params = urllib.parse.urlencode({
                    'client': 'gtx',
                    'sl': 'zh-CN',
                    'tl': target_lang,
                    'dt': 't',
                    'q': text
                })
                full_url = f"{url}?{params}"
                req = urllib.request.Request(full_url)
                req.add_header('User-Agent', 'Mozilla/5.0')
                
                with urllib.request.urlopen(req, timeout=20) as response:
                    data = json_lib.loads(response.read().decode('utf-8'))
                
                result = ''.join([item[0] for item in data[0] if item[0]])
                
                self.deepl_output.delete("1.0", tk.END)
                self.deepl_output.insert("1.0", result)
                return
            except:
                pass
            
            # 方法2: 腾讯翻译API (免费配额)
            try:
                import hashlib
                import time
                
                secret_id = ''  # 可以配置
                secret_key = ''
                
                # 使用免费的彩云翻译
                url = "https://api.interpreter.caiyunai.com/v1/translator"
                
                headers = {
                    'Content-Type': 'application/json',
                    'Authorization': 'Bearer demo'
                }
                
                data = json_lib.dumps({
                    'source': ['zh'],
                    'target': target_lang,
                    'q': [text]
                }).encode('utf-8')
                
                req = urllib.request.Request(url, data=data, headers=headers)
                
                with urllib.request.urlopen(req, timeout=20) as response:
                    result_data = json_lib.loads(response.read().decode('utf-8'))
                    result = result_data.get('target', [''])[0]
                
                self.deepl_output.delete("1.0", tk.END)
                self.deepl_output.insert("1.0", result)
                return
            except:
                pass
            
            # 方法3: 返回网络错误提示
            self.deepl_output.delete("1.0", tk.END)
            self.deepl_output.insert("1.0", "网络连接超时，请检查网络后重试")
            
        except Exception as e:
            self.deepl_output.delete("1.0", tk.END)
            self.deepl_output.insert("1.0", f"翻译失败: {str(e)}")
        """DeepL翻译"""
        try:
            target_lang = LANGUAGES.get(self.lang_var.get(), "en")
            api_key = self.config.get("deepl_api_key", "")
            
            # 尝试使用DeepL免费API
            url = "https://api-free.deepl.com/v2/translate"
            
            # 如果没有API Key，使用备用方法
            if not api_key:
                # 使用Google官方翻译API作为备用
                url = "https://translate.googleapis.com/translate_a/single"
                params = urllib.parse.urlencode({
                    'client': 'gtx',
                    'sl': 'zh-CN',
                    'tl': target_lang,
                    'dt': 't',
                    'q': text
                })
                full_url = f"{url}?{params}"
                req = urllib.request.Request(full_url)
                req.add_header('User-Agent', 'Mozilla/5.0')
                
                with urllib.request.urlopen(req, timeout=15) as response:
                    data = json_lib.loads(response.read().decode('utf-8'))
                
                result = ''.join([item[0] for item in data[0] if item[0]])
            else:
                # 使用DeepL API
                data = urllib.parse.urlencode({
                    'auth_key': api_key,
                    'text': text,
                    'source_lang': 'ZH',
                    'target_lang': target_lang.upper()
                }).encode('utf-8')
                
                req = urllib.request.Request(url, data=data)
                req.add_header('Content-Type', 'application/x-www-form-urlencoded')
                
                with urllib.request.urlopen(req, timeout=15) as response:
                    result_data = json_lib.loads(response.read().decode('utf-8'))
                
                if 'translations' in result_data:
                    result = result_data['translations'][0]['text']
                else:
                    result = "翻译失败"
            
            self.deepl_output.delete("1.0", tk.END)
            self.deepl_output.insert("1.0", result)
            
        except Exception as e:
            self.deepl_output.delete("1.0", tk.END)
            self.deepl_output.insert("1.0", f"DeepL翻译失败: {str(e)}")
    
    def generate_reply(self, original_text, translated_text):
        """生成优化回复"""
        try:
            self.status_label.config(text="正在生成优化回复...")
            self.root.update()
            
            context = self.context_entry.get().strip()
            
            # 设置OpenAI API Key
            openai.api_key = self.config.get("api_key")
            target_lang = LANGUAGES.get(self.lang_var.get(), "English")
            
            # 构建prompt
            prompt = f"""You are a native {target_lang} speaker helping with WhatsApp messaging. 
Based on the following message, provide a more natural and polished response in {target_lang}.

Original: {original_text}
Translation: {translated_text}
Context: {context if context else 'No additional context'}

Please provide a natural response (1-2 sentences) in {target_lang}:
Response:"""
            
            # 调用API
            response = openai.chat.completions.create(
                model=self.config.get("model", "gpt-3.5-turbo"),
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150,
                temperature=0.7
            )
            
            reply = response.choices[0].message.content.strip()
            
            self.reply_text.delete("1.0", tk.END)
            self.reply_text.insert("1.0", reply)
            
            self.status_label.config(text="全部完成!")
            
        except Exception as e:
            self.reply_text.delete("1.0", tk.END)
            self.reply_text.insert("1.0", f"生成回复失败: {str(e)}")
    
    def copy_to_clipboard(self, text_widget, label):
        """复制到剪贴板"""
        text = text_widget.get("1.0", tk.END).strip()
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.status_label.config(text=f"{label}已复制到剪贴板")
    
    def clear_all(self):
        """清空所有内容"""
        self.input_text.delete("1.0", tk.END)
        self.context_entry.delete(0, tk.END)
        self.google_output.delete("1.0", tk.END)
        self.deepl_output.delete("1.0", tk.END)
        self.reply_text.delete("1.0", tk.END)
        self.status_label.config(text="已清空")
    
    def open_settings(self):
        """打开设置窗口"""
        settings_win = tk.Toplevel(self.root)
        settings_win.title("设置")
        settings_win.geometry("480x480")
        settings_win.resizable(False, False)
        settings_win.configure(bg=self.colors['bg'])
        
        # OpenAI API Key
        tk.Label(
            settings_win,
            text="OpenAI API Key (智能回复):",
            font=("Microsoft YaHei", 10),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).pack(anchor=tk.W, padx=20, pady=(15, 3))
        
        api_key_entry = tk.Entry(
            settings_win,
            font=("Arial", 10),
            bg=self.colors['input_bg'],
            fg=self.colors['text'],
            bd=0,
            highlightthickness=1,
            highlightcolor=self.colors['whatsapp_green'],
            show="*"
        )
        api_key_entry.pack(fill=tk.X, padx=20, pady=(0, 5))
        api_key_entry.insert(0, self.config.get("api_key", ""))
        
        # DeepL API Key
        tk.Label(
            settings_win,
            text="DeepL API Key (可选，更精准):",
            font=("Microsoft YaHei", 10),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).pack(anchor=tk.W, padx=20, pady=(10, 3))
        
        deepl_entry = tk.Entry(
            settings_win,
            font=("Arial", 10),
            bg=self.colors['input_bg'],
            fg=self.colors['text'],
            bd=0,
            highlightthickness=1,
            highlightcolor=self.colors['deepl_red'],
            show="*"
        )
        deepl_entry.pack(fill=tk.X, padx=20, pady=(0, 10))
        deepl_entry.insert(0, self.config.get("deepl_api_key", ""))
        
        # 百度翻译 API
        tk.Label(
            settings_win,
            text="百度翻译 API (可选):",
            font=("Microsoft YaHei", 10),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).pack(anchor=tk.W, padx=20, pady=(10, 3))
        
        baidu_appid_entry = tk.Entry(
            settings_win,
            font=("Arial", 10),
            bg=self.colors['input_bg'],
            fg=self.colors['text'],
            bd=0,
            highlightthickness=1,
            highlightcolor='#2932E1'
        )
        baidu_appid_entry.pack(fill=tk.X, padx=20, pady=(0, 2))
        baidu_appid_entry.insert(0, self.config.get("baidu_appid", ""))
        
        baidu_secret_entry = tk.Entry(
            settings_win,
            font=("Arial", 10),
            bg=self.colors['input_bg'],
            fg=self.colors['text'],
            bd=0,
            highlightthickness=1,
            highlightcolor='#2932E1',
            show="*"
        )
        baidu_secret_entry.pack(fill=tk.X, padx=20, pady=(2, 10))
        baidu_secret_entry.insert(0, self.config.get("baidu_secret", ""))
        
        # 说明
        
        # 说明
        info_text = tk.Label(
            settings_win,
            text="• 不配置API Key: 使用免费翻译\n"
                 "• 配置OpenAI: 启用智能回复功能\n"
                 "• 配置DeepL: 使用更精准翻译\n"
                 "• 配置百度: 显示百度翻译结果\n\n"
                 "免费API申请:\n"
                 "• OpenAI: platform.openai.com/api-keys\n"
                 "• DeepL: deepl.com/pro-api\n"
                 "• 百度: fanyi-api.baidu.com",
                 "• 配置OpenAI: 启用智能回复功能\n"
                 "• 配置DeepL: 使用更精准的翻译\n\n"
                 "免费API申请:\n"
                 "• OpenAI: https://platform.openai.com/api-keys\n"
                 "• DeepL: https://www.deepl.com/pro-api",
            font=("Microsoft YaHei", 8),
            bg=self.colors['bg'],
            fg=self.colors['text_secondary'],
            justify=tk.LEFT
        )
        info_text.pack(anchor=tk.W, padx=20, pady=5)
        
        # 保存按钮
        def save_settings():
            self.config["api_key"] = api_key_entry.get().strip()
        self.config["deepl_api_key"] = deepl_entry.get().strip()
            self.config["baidu_appid"] = baidu_appid_entry.get().strip()
            self.config["baidu_secret"] = baidu_secret_entry.get().strip()
            self.save_config()
            settings_win.destroy()
            messagebox.showinfo("设置", "设置已保存！")
        
        save_btn = tk.Button(
            settings_win,
            text="保存设置",
            font=("Microsoft YaHei", 11, "bold"),
            bg=self.colors['whatsapp_green'],
            fg=self.colors['text'],
            bd=0,
            padx=25,
            pady=8,
            cursor="hand2",
            command=save_settings
        )
        save_btn.pack(pady=15)


def main():
    root = tk.Tk()
    app = WhatsAppTranslator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
