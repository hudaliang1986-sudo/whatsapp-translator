# -*- coding: utf-8 -*-
"""
WhatsApp Translator Assistant
多引擎翻译助手 - Google + DeepL + 智能回复

Version: 1.0.1
GitHub: https://github.com/hudaliang1986-sudo/whatsapp-translator
"""

VERSION = "1.0.1"
GITHUB_REPO = "hudaliang1986-sudo/whatsapp-translator"

import tkinter as tk
from tkinter import ttk, messagebox
import json
import urllib.request
import urllib.parse
import json as json_lib
import hashlib
import random
from pathlib import Path

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

# 语言包
LANG = {
    "zh": {
        "title": "WhatsApp 多引擎翻译助手",
        "settings": "设置",
        "target_lang": "目标语言:",
        "engine": "翻译引擎:",
        "read_clipboard": "读取剪贴板",
        "input_text": "输入要翻译的内容:",
        "context": "对话上下文 (可选):",
        "translate": "翻译",
        "clear": "清空",
        "translation1": "翻译结果 1 (Google):",
        "translation2": "翻译结果 2:",
        "ai_reply": "智能优化回复:",
        "copy": "复制",
        "copy_reply": "复制回复",
        "ready": "就绪 - 选择引擎后点击翻译",
        "translating": "正在翻译...",
        "complete": "翻译完成",
        "not_configured": "未配置",
        "configured": "已配置",
        "need_api": "请在设置中配置API",
        "openai_key": "OpenAI API Key (智能回复):",
        "deepl_key": "DeepL API Key (可选，更精准):",
        "baidu_key": "百度翻译 API (可选):",
        "appid": "AppID:",
        "secret": "Secret Key:",
        "no_api": "- 不配置API: 使用免费翻译\n- 配置OpenAI: 启用智能回复\n- 配置DeepL: 更精准翻译\n- 配置百度: 百度翻译结果",
        "get_api": "API申请地址:",
        "save": "保存设置",
        "saved": "设置已保存!",
        "check_update": "有可用更新",
        "current_ver": "当前版本",
        "available": "可用",
        "language": "界面语言:",
        "chinese": "中文",
        "english": "English"
    },
    "en": {
        "title": "WhatsApp Multi-Engine Translator",
        "settings": "Settings",
        "target_lang": "Target Language:",
        "engine": "Engine:",
        "read_clipboard": "Read Clipboard",
        "input_text": "Input text to translate:",
        "context": "Context (optional):",
        "translate": "Translate",
        "clear": "Clear",
        "translation1": "Translation 1 (Google):",
        "translation2": "Translation 2:",
        "ai_reply": "AI Reply Suggestion:",
        "copy": "Copy",
        "copy_reply": "Copy Reply",
        "ready": "Ready - Select engine and click Translate",
        "translating": "Translating...",
        "complete": "Translation complete",
        "not_configured": "Not Configured",
        "configured": "Configured",
        "need_api": "Configure API in Settings",
        "openai_key": "OpenAI API Key (AI Reply):",
        "deepl_key": "DeepL API Key (Optional):",
        "baidu_key": "Baidu Translation API (Optional):",
        "appid": "AppID:",
        "secret": "Secret Key:",
        "no_api": "- No API: Free translation\n- OpenAI: AI reply\n- DeepL: More accurate\n- Baidu: Baidu translation",
        "get_api": "Get API:",
        "save": "Save Settings",
        "saved": "Settings saved!",
        "check_update": "Update available",
        "current_ver": "Current",
        "language": "Language:",
        "chinese": "中文",
        "english": "English",
        "available": "Available"
    }
}

LANGUAGES = {
    "English": "en",
    "Chinese": "zh-CN",
    "Japanese": "ja",
    "Korean": "ko",
    "French": "fr",
    "German": "de",
    "Spanish": "es",
    "Portuguese": "pt",
    "Russian": "ru",
    "Arabic": "ar"
}

TRANSLATORS = {
    "Google (MyMemory)": "google",
    "DeepL": "deepl",
    "Google (Official)": "google_official"
}


class WhatsAppTranslator:
    def __init__(self, root):
        self.root = root
        self.root.title(LANG["zh"]["title"])
        self.root.geometry("750x980")
        self.root.minsize(600, 700)
        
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
        self.config = self.load_config()
        self.ui_lang = self.config.get("ui_language", "zh")
        self.setup_ui()
        
    def t(self, key):
        return LANG.get(self.ui_lang, LANG["zh"]).get(key, key)
    
    def load_config(self):
        config_path = Path(__file__).parent / "config.json"
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            "api_key": "", 
            "model": "gpt-3.5-turbo", 
            "target_lang": "English",
            "translator": "Google (MyMemory)",
            "deepl_api_key": "",
            "baidu_appid": "",
            "baidu_secret": "",
            "ui_language": "zh"
        }
    
    def save_config(self):
        config_path = Path(__file__).parent / "config.json"
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
    
    def setup_ui(self):
        # Title
        title_frame = tk.Frame(self.root, bg=self.colors['bg'])
        title_frame.pack(fill=tk.X, padx=20, pady=(20, 10))
        
        self.title_label = tk.Label(
            title_frame,
            text=self.t("title"),
            font=("Microsoft YaHei", 18, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['whatsapp_green']
        )
        self.title_label.pack(side=tk.LEFT)
        
        self.settings_btn = tk.Button(
            title_frame,
            text=self.t("settings"),
            font=("Microsoft YaHei", 10),
            bg=self.colors['input_bg'],
            fg=self.colors['text'],
            bd=0,
            padx=10,
            pady=5,
            cursor="hand2",
            command=self.open_settings
        )
        self.settings_btn.pack(side=tk.RIGHT)
        
        # Options
        options_frame = tk.Frame(self.root, bg=self.colors['bg'])
        options_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        tk.Label(
            options_frame,
            text=self.t("target_lang"),
            font=("Microsoft YaHei", 11),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).pack(side=tk.LEFT)
        
        self.lang_var = tk.StringVar(value=self.config.get("target_lang", "English"))
        self.lang_combo = ttk.Combobox(
            options_frame,
            textvariable=self.lang_var,
            values=list(LANGUAGES.keys()),
            state="readonly",
            width=10
        )
        self.lang_combo.pack(side=tk.LEFT, padx=(5, 20))
        self.lang_combo.bind("<<ComboboxSelected>>", self.on_lang_change)
        
        tk.Label(
            options_frame,
            text=self.t("engine"),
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
        
        self.read_btn = tk.Button(
            options_frame,
            text=self.t("read_clipboard"),
            font=("Microsoft YaHei", 10),
            bg=self.colors['whatsapp_dark'],
            fg=self.colors['text'],
            bd=0,
            padx=15,
            pady=8,
            cursor="hand2",
            command=self.read_from_clipboard
        )
        self.read_btn.pack(side=tk.RIGHT)
        
        # Input
        input_frame = tk.Frame(self.root, bg=self.colors['bg'])
        input_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(
            input_frame,
            text=self.t("input_text"),
            font=("Microsoft YaHei", 11),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).pack(anchor=tk.W, pady=(0, 5))
        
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
        
        tk.Label(
            input_frame,
            text=self.t("context"),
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
        
        # Buttons
        btn_frame = tk.Frame(self.root, bg=self.colors['bg'])
        btn_frame.pack(fill=tk.X, padx=20, pady=15)
        
        self.translate_btn = tk.Button(
            btn_frame,
            text=self.t("translate"),
            font=("Microsoft YaHei", 12, "bold"),
            bg=self.colors['whatsapp_green'],
            fg=self.colors['text'],
            bd=0,
            padx=30,
            pady=10,
            cursor="hand2",
            command=self.translate_all
        )
        self.translate_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.clear_btn = tk.Button(
            btn_frame,
            text=self.t("clear"),
            font=("Microsoft YaHei", 11),
            bg=self.colors['input_bg'],
            fg=self.colors['text_secondary'],
            bd=0,
            padx=20,
            pady=10,
            cursor="hand2",
            command=self.clear_all
        )
        self.clear_btn.pack(side=tk.LEFT)
        
        separator = ttk.Separator(self.root, orient='horizontal')
        separator.pack(fill=tk.X, padx=20, pady=10)
        
        # Output 1
        output1_frame = tk.Frame(self.root, bg=self.colors['bg'])
        output1_frame.pack(fill=tk.X, padx=20, pady=5)
        
        google_header = tk.Frame(output1_frame, bg=self.colors['bg'])
        google_header.pack(fill=tk.X)
        
        tk.Label(
            google_header,
            text=self.t("translation1"),
            font=("Microsoft YaHei", 11, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['google_blue']
        ).pack(side=tk.LEFT)
        
        self.google_status = tk.Label(
            google_header,
            text=self.t("available"),
            font=("Microsoft YaHei", 9),
            bg=self.colors['bg'],
            fg=self.colors['whatsapp_green']
        )
        self.google_status.pack(side=tk.RIGHT)
        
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
        
        copy_google_btn = tk.Button(
            output1_frame,
            text=self.t("copy"),
            font=("Microsoft YaHei", 9),
            bg=self.colors['input_bg'],
            fg=self.colors['text_secondary'],
            bd=0,
            padx=12,
            pady=3,
            cursor="hand2",
            command=lambda: self.copy_to_clipboard(self.google_output, "Translation 1")
        )
        copy_google_btn.pack(anchor=tk.E)
        
        # Output 2
        output2_frame = tk.Frame(self.root, bg=self.colors['bg'])
        output2_frame.pack(fill=tk.X, padx=20, pady=5)
        
        translator2_header = tk.Frame(output2_frame, bg=self.colors['bg'])
        translator2_header.pack(fill=tk.X)
        
        self.translator2_label = tk.Label(
            translator2_header,
            text=self.t("translation2"),
            font=("Microsoft YaHei", 11, "bold"),
            bg=self.colors['bg'],
            fg=self.colors['deepl_red']
        )
        self.translator2_label.pack(side=tk.LEFT)
        
        self.translator2_status = tk.Label(
            translator2_header,
            text=self.t("not_configured"),
            font=("Microsoft YaHei", 9),
            bg=self.colors['bg'],
            fg=self.colors['text_secondary']
        )
        self.translator2_status.pack(side=tk.RIGHT)
        
        if self.config.get("baidu_appid") and self.config.get("baidu_secret"):
            self.translator2_status.config(text=self.t("configured"), fg=self.colors['whatsapp_green'])
        elif self.config.get("deepl_api_key"):
            self.translator2_status.config(text=self.t("configured"), fg=self.colors['whatsapp_green'])
        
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
        
        copy_deepl_btn = tk.Button(
            output2_frame,
            text=self.t("copy"),
            font=("Microsoft YaHei", 9),
            bg=self.colors['input_bg'],
            fg=self.colors['text_secondary'],
            bd=0,
            padx=12,
            pady=3,
            cursor="hand2",
            command=lambda: self.copy_to_clipboard(self.deepl_output, "Translation 2")
        )
        copy_deepl_btn.pack(anchor=tk.E)
        
        # AI Reply
        separator2 = ttk.Separator(self.root, orient='horizontal')
        separator2.pack(fill=tk.X, padx=20, pady=10)
        
        reply_frame = tk.Frame(self.root, bg=self.colors['bg'])
        reply_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=5)
        
        tk.Label(
            reply_frame,
            text=self.t("ai_reply"),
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
        
        copy_reply_btn = tk.Button(
            reply_frame,
            text=self.t("copy_reply"),
            font=("Microsoft YaHei", 9),
            bg=self.colors['input_bg'],
            fg=self.colors['text_secondary'],
            bd=0,
            padx=12,
            pady=3,
            cursor="hand2",
            command=lambda: self.copy_to_clipboard(self.reply_text, "Reply")
        )
        copy_reply_btn.pack(anchor=tk.E)
        
        # Status
        status_frame = tk.Frame(self.root, bg=self.colors['bg'])
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=20, pady=10)
        
        self.status_label = tk.Label(
            status_frame,
            text=self.t("ready"),
            font=("Microsoft YaHei", 9),
            bg=self.colors['bg'],
            fg=self.colors['text_secondary'],
            anchor=tk.W
        )
        self.status_label.pack(side=tk.LEFT)
        
        version_label = tk.Label(
            status_frame,
            text=f"v{VERSION}",
            font=("Microsoft YaHei", 8),
            bg=self.colors['bg'],
            fg=self.colors['text_secondary']
        )
        version_label.pack(side=tk.RIGHT)
        
        self.check_update()
    
    def on_lang_change(self, event=None):
        self.config["target_lang"] = self.lang_var.get()
        self.save_config()
    
    def on_translator_change(self, event=None):
        self.config["translator"] = self.translator_var.get()
        self.save_config()
        self.status_label.config(text=f"Switched to: {self.translator_var.get()}")
    
    def read_from_clipboard(self):
        try:
            clipboard_text = self.root.clipboard_get()
            if clipboard_text and len(clipboard_text) > 0:
                self.input_text.delete("1.0", tk.END)
                self.input_text.insert("1.0", clipboard_text)
                self.status_label.config(text="Read from clipboard")
            else:
                self.status_label.config(text="Clipboard empty")
        except:
            self.status_label.config(text="Paste content into input")
    
    def translate_all(self):
        text = self.input_text.get("1.0", tk.END).strip()
        
        if not text:
            messagebox.showwarning("Warning", "Please enter text to translate")
            return
        
        self.status_label.config(text=self.t("translating"))
        self.translate_google(text)
        
        has_baidu = bool(self.config.get("baidu_appid") and self.config.get("baidu_secret"))
        has_deepl = bool(self.config.get("deepl_api_key"))
        
        if has_baidu or has_deepl:
            self.translate_deepl(text)
        else:
            self.deepl_output.delete("1.0", tk.END)
            self.deepl_output.insert("1.0", self.t("need_api"))
        
        if self.config.get("api_key"):
            google_result = self.google_output.get("1.0", tk.END).strip()
            self.generate_reply(text, google_result)
        else:
            self.reply_text.delete("1.0", tk.END)
            self.reply_text.insert("1.0", self.t("need_api"))
    
    def translate_google(self, text):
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
                result = "Translation failed"
            
            self.google_output.delete("1.0", tk.END)
            self.google_output.insert("1.0", result)
            self.status_label.config(text=self.t("complete"))
            
        except Exception as e:
            self.google_output.delete("1.0", tk.END)
            self.google_output.insert("1.0", f"Google {self.t('translation1')}: {str(e)}")
    
    def translate_deepl(self, text):
        try:
            target_lang = LANGUAGES.get(self.lang_var.get(), "en")
            api_key = self.config.get("deepl_api_key", "")
            
            if not api_key:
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
            else:
                url = "https://api-free.deepl.com/v2/translate"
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
                    result = "Translation failed"
            
            self.deepl_output.delete("1.0", tk.END)
            self.deepl_output.insert("1.0", result)
            
        except Exception as e:
            self.deepl_output.delete("1.0", tk.END)
            self.deepl_output.insert("1.0", f"Translation failed: {str(e)}")
    
    def generate_reply(self, original_text, translated_text):
        try:
            self.status_label.config(text="Generating AI reply...")
            self.root.update()
            
            context = self.context_entry.get().strip()
            openai.api_key = self.config.get("api_key")
            target_lang = LANGUAGES.get(self.lang_var.get(), "English")
            
            prompt = f"""You are a native {target_lang} speaker helping with WhatsApp messaging. 
Based on the following message, provide a more natural and polished response in {target_lang}.

Original: {original_text}
Translation: {translated_text}
Context: {context if context else 'No additional context'}

Please provide a natural response (1-2 sentences) in {target_lang}:
Response:"""
            
            response = openai.chat.completions.create(
                model=self.config.get("model", "gpt-3.5-turbo"),
                messages=[{"role": "user", "content": prompt}],
                max_tokens=150,
                temperature=0.7
            )
            
            reply = response.choices[0].message.content.strip()
            
            self.reply_text.delete("1.0", tk.END)
            self.reply_text.insert("1.0", reply)
            
            self.status_label.config(text="Complete!")
            
        except Exception as e:
            self.reply_text.delete("1.0", tk.END)
            self.reply_text.insert("1.0", f"AI reply failed: {str(e)}")
    
    def copy_to_clipboard(self, text_widget, label):
        text = text_widget.get("1.0", tk.END).strip()
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.status_label.config(text=f"{label} copied")
    
    def clear_all(self):
        self.input_text.delete("1.0", tk.END)
        self.context_entry.delete(0, tk.END)
        self.google_output.delete("1.0", tk.END)
        self.deepl_output.delete("1.0", tk.END)
        self.reply_text.delete("1.0", tk.END)
        self.status_label.config(text="Cleared")
    
    def check_update(self):
        try:
            import threading
            
            def check():
                try:
                    url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
                    req = urllib.request.Request(url)
                    req.add_header('User-Agent', 'WhatsApp-Translator')
                    
                    with urllib.request.urlopen(req, timeout=10) as response:
                        data = json_lib.loads(response.read().decode('utf-8'))
                        latest_version = data.get('tag_name', '').replace('v', '')
                        
                        if latest_version and latest_version != VERSION:
                            self.root.after(0, lambda: self.status_label.config(
                                text=f"{self.t('check_update')}: v{latest_version}",
                                fg='#FFA500'
                            ))
                except:
                    pass
            
            thread = threading.Thread(target=check, daemon=True)
            thread.start()
        except:
            pass
    
    def open_settings(self):
        settings_win = tk.Toplevel(self.root)
        settings_win.title(self.t("settings"))
        settings_win.geometry("500x480")
        settings_win.minsize(400, 400)
        settings_win.configure(bg=self.colors['bg'])
        
        # Language selection
        lang_frame = tk.Frame(settings_win, bg=self.colors['bg'])
        lang_frame.pack(fill=tk.X, padx=20, pady=(15, 10))
        
        tk.Label(
            lang_frame,
            text=self.t("language"),
            font=("Microsoft YaHei", 11),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).pack(side=tk.LEFT)
        
        self.ui_lang_var = tk.StringVar(value=self.ui_lang)
        ui_lang_combo = ttk.Combobox(
            lang_frame,
            textvariable=self.ui_lang_var,
            values=["zh", "en"],
            state="readonly",
            width=10
        )
        ui_lang_combo.pack(side=tk.LEFT, padx=10)
        ui_lang_combo.bind("<<ComboboxSelected>>", lambda e: self.change_ui_language(settings_win))
        
        # OpenAI
        tk.Label(
            settings_win,
            text=self.t("openai_key"),
            font=("Microsoft YaHei", 10),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).pack(anchor=tk.W, padx=20, pady=(10, 3))
        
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
        
        # DeepL
        tk.Label(
            settings_win,
            text=self.t("deepl_key"),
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
        
        # Baidu
        tk.Label(
            settings_win,
            text=self.t("baidu_key"),
            font=("Microsoft YaHei", 10),
            bg=self.colors['bg'],
            fg=self.colors['text']
        ).pack(anchor=tk.W, padx=20, pady=(10, 3))
        
        baidu_frame = tk.Frame(settings_win, bg=self.colors['bg'])
        baidu_frame.pack(fill=tk.X, padx=20)
        
        baidu_appid_entry = tk.Entry(
            baidu_frame,
            font=("Arial", 10),
            bg=self.colors['input_bg'],
            fg=self.colors['text'],
            bd=0,
            highlightthickness=1,
            highlightcolor='#2932E1'
        )
        baidu_appid_entry.pack(fill=tk.X, pady=(0, 2))
        baidu_appid_entry.insert(0, self.config.get("baidu_appid", ""))
        
        baidu_secret_entry = tk.Entry(
            baidu_frame,
            font=("Arial", 10),
            bg=self.colors['input_bg'],
            fg=self.colors['text'],
            bd=0,
            highlightthickness=1,
            highlightcolor='#2932E1',
            show="*"
        )
        baidu_secret_entry.pack(fill=tk.X, pady=(2, 10))
        baidu_secret_entry.insert(0, self.config.get("baidu_secret", ""))
        
        # Info
        info_text = tk.Label(
            settings_win,
            text=self.t("no_api") + "\n\n" + self.t("get_api") + "\n- OpenAI: platform.openai.com\n- DeepL: deepl.com\n- Baidu: fanyi-api.baidu.com",
            font=("Microsoft YaHei", 8),
            bg=self.colors['bg'],
            fg=self.colors['text_secondary'],
            justify=tk.LEFT,
            anchor=tk.W
        )
        info_text.pack(anchor=tk.W, padx=20, pady=5)
        
        def save_settings():
            self.config["api_key"] = api_key_entry.get().strip()
            self.config["deepl_api_key"] = deepl_entry.get().strip()
            self.config["baidu_appid"] = baidu_appid_entry.get().strip()
            self.config["baidu_secret"] = baidu_secret_entry.get().strip()
            self.config["ui_language"] = self.ui_lang_var.get()
            self.save_config()
            settings_win.destroy()
            messagebox.showinfo(self.t("settings"), self.t("saved"))
        
        save_btn = tk.Button(
            settings_win,
            text=self.t("save"),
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
    
    def change_ui_language(self, settings_win):
        self.ui_lang = self.ui_lang_var.get()
        self.config["ui_language"] = self.ui_lang
        self.save_config()
        messagebox.showinfo(self.t("settings"), "Language changed! Please restart the app.")


def main():
    root = tk.Tk()
    app = WhatsAppTranslator(root)
    root.mainloop()


if __name__ == "__main__":
    main()
