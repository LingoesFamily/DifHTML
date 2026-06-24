import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from diff_engine import generate_html_diff
from ai_summarizer import summarize_diff
from report_generator import generate_markdown_report
import threading
import openai
import webbrowser

def get_base_dir():
    """获取程序运行目录（兼容打包后的EXE）"""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))

BASE_DIR = get_base_dir()
OUTPUT_DIR = os.path.join(BASE_DIR, "outputs")

class DiffAnalyzerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("HTML 差异对比分析器")
        self.root.geometry("850x700")
        self.root.resizable(True, True)
        
        self.file1_path = tk.StringVar()
        self.file2_path = tk.StringVar()
        self.output_path = tk.StringVar(value=os.path.join(OUTPUT_DIR, "summary.md"))
        self.use_ai = tk.BooleanVar(value=True)
        self.api_key = tk.StringVar()
        self.api_key_status = tk.StringVar(value="未配置")
        self.diff_html_path = os.path.join(OUTPUT_DIR, "diff_report.html")
        
        self._create_widgets()
        
    def _create_widgets(self):
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # === API Key 设置区域 ===
        api_frame = ttk.LabelFrame(main_frame, text="DeepSeek API 设置", padding="5")
        api_frame.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        api_frame.columnconfigure(1, weight=1)
        
        ttk.Label(api_frame, text="API Key:").grid(row=0, column=0, sticky=tk.W, pady=2)
        api_entry = ttk.Entry(api_frame, textvariable=self.api_key, width=50, show="*")
        api_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5, pady=2)
        
        ttk.Button(api_frame, text="测试连接", command=self._test_api).grid(row=0, column=2, pady=2)
        
        self.api_status_label = ttk.Label(api_frame, textvariable=self.api_key_status, foreground="gray")
        self.api_status_label.grid(row=0, column=3, padx=5, pady=2)
        
        # === 文件选择区域 ===
        ttk.Separator(main_frame, orient=tk.HORIZONTAL).grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        
        # 原文件选择
        ttk.Label(main_frame, text="原文件:").grid(row=2, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.file1_path, width=50).grid(row=2, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(main_frame, text="浏览...", command=self._browse_file1).grid(row=2, column=2, pady=5)
        
        # 对照文件选择
        ttk.Label(main_frame, text="对照文件:").grid(row=3, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.file2_path, width=50).grid(row=3, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(main_frame, text="浏览...", command=self._browse_file2).grid(row=3, column=2, pady=5)
        
        # 输出文件选择
        ttk.Label(main_frame, text="输出文件:").grid(row=4, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.output_path, width=50).grid(row=4, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        ttk.Button(main_frame, text="浏览...", command=self._browse_output).grid(row=4, column=2, pady=5)
        
        # AI归纳选项
        ai_frame = ttk.Frame(main_frame)
        ai_frame.grid(row=5, column=0, columnspan=3, sticky=tk.W, pady=5)
        ttk.Checkbutton(ai_frame, text="启用 AI 智能归纳", variable=self.use_ai).pack(side=tk.LEFT)
        
        # 按钮区域
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=6, column=0, columnspan=3, pady=10)
        
        self.run_btn = ttk.Button(btn_frame, text="开始对比", command=self._run_analysis)
        self.run_btn.pack(side=tk.LEFT, padx=5)
        
        self.view_btn = ttk.Button(btn_frame, text="查看 HTML 报告", command=self._view_report, state=tk.DISABLED)
        self.view_btn.pack(side=tk.LEFT, padx=5)
        
        self.open_folder_btn = ttk.Button(btn_frame, text="打开输出文件夹", command=self._open_output_folder)
        self.open_folder_btn.pack(side=tk.LEFT, padx=5)
        
        # 进度/日志显示区
        ttk.Label(main_frame, text="运行日志:").grid(row=7, column=0, sticky=tk.W, pady=5)
        self.log_text = scrolledtext.ScrolledText(main_frame, height=10, state=tk.DISABLED)
        self.log_text.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        main_frame.rowconfigure(8, weight=1)
        
    def _test_api(self):
        key = self.api_key.get().strip()
        if not key:
            messagebox.showwarning("提示", "请输入 API Key")
            return
            
        self.api_key_status.set("测试中...")
        self.api_status_label.config(foreground="blue")
        self.root.update_idletasks()
        
        def do_test():
            try:
                client = openai.OpenAI(
                    api_key=key,
                    base_url="https://api.deepseek.com/v1"
                )
                response = client.chat.completions.create(
                    model="deepseek-chat",
                    messages=[{"role": "user", "content": "Hi"}],
                    max_tokens=10
                )
                self.root.after(0, lambda: self._on_api_test_success())
            except Exception as e:
                self.root.after(0, lambda: self._on_api_test_fail(str(e)))
                
        thread = threading.Thread(target=do_test)
        thread.daemon = True
        thread.start()
        
    def _on_api_test_success(self):
        self.api_key_status.set("连接成功")
        self.api_status_label.config(foreground="green")
        messagebox.showinfo("成功", "API Key 验证成功！")
        
    def _on_api_test_fail(self, error):
        self.api_key_status.set("连接失败")
        self.api_status_label.config(foreground="red")
        messagebox.showerror("失败", f"API Key 验证失败:\n{error}")
        
    def _browse_file1(self):
        filename = filedialog.askopenfilename(
            title="选择原文件",
            filetypes=[("HTML 文件", "*.html *.htm"), ("所有文件", "*.*")]
        )
        if filename:
            self.file1_path.set(filename)
            
    def _browse_file2(self):
        filename = filedialog.askopenfilename(
            title="选择对照文件",
            filetypes=[("HTML 文件", "*.html *.htm"), ("所有文件", "*.*")]
        )
        if filename:
            self.file2_path.set(filename)
            
    def _browse_output(self):
        filename = filedialog.asksaveasfilename(
            title="选择输出文件",
            defaultextension=".md",
            filetypes=[("Markdown 文件", "*.md"), ("所有文件", "*.*")]
        )
        if filename:
            self.output_path.set(filename)
            
    def _view_report(self):
        if os.path.exists(self.diff_html_path):
            webbrowser.open(self.diff_html_path)
        else:
            messagebox.showwarning("提示", "HTML 报告尚未生成，请先运行对比分析")
            
    def _open_output_folder(self):
        if os.path.exists(OUTPUT_DIR):
            os.startfile(OUTPUT_DIR)
        else:
            messagebox.showwarning("提示", "输出文件夹尚未创建")
            
    def _log(self, message):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.root.update_idletasks()
        
    def _run_analysis(self):
        # 验证输入
        if not self.file1_path.get():
            messagebox.showerror("错误", "请选择原文件")
            return
        if not self.file2_path.get():
            messagebox.showerror("错误", "请选择对照文件")
            return
        if not os.path.exists(self.file1_path.get()):
            messagebox.showerror("错误", f"原文件不存在: {self.file1_path.get()}")
            return
        if not os.path.exists(self.file2_path.get()):
            messagebox.showerror("错误", f"对照文件不存在: {self.file2_path.get()}")
            return
            
        # 禁用按钮，防止重复点击
        self.run_btn.config(state=tk.DISABLED)
        self.view_btn.config(state=tk.DISABLED)
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        
        # 在新线程中运行，避免阻塞 GUI
        thread = threading.Thread(target=self._do_analysis)
        thread.daemon = True
        thread.start()
        
    def _do_analysis(self):
        try:
            file1 = self.file1_path.get()
            file2 = self.file2_path.get()
            output = self.output_path.get()
            
            # 创建输出目录（使用绝对路径）
            os.makedirs(OUTPUT_DIR, exist_ok=True)
            output_dir = os.path.dirname(output)
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
            
            # 1. 生成HTML差异对比
            self._log("正在生成HTML差异对比...")
            html_diff, changes = generate_html_diff(
                file1, 
                file2,
                output_path=self.diff_html_path
            )
            self._log(f"HTML对比已生成: {self.diff_html_path}")
            self._log(f"发现 {len(changes)} 处差异")
            
            # 2. AI总结（可选）
            ai_summary = ""
            api_key = self.api_key.get().strip()
            if self.use_ai.get() and api_key:
                self._log("正在调用DeepSeek API进行智能总结...")
                try:
                    ai_summary = summarize_diff(
                        html_diff, 
                        file1, 
                        file2,
                        api_key
                    )
                    self._log("AI总结完成")
                except Exception as e:
                    self._log(f"AI总结失败: {e}")
                    ai_summary = "（AI总结失败，请检查API Key和网络连接）"
            else:
                self._log("跳过AI总结")
                ai_summary = "（未启用AI总结）"
            
            # 3. 生成Markdown报告
            self._log("正在生成Markdown报告...")
            report_path = generate_markdown_report(
                file1, 
                file2, 
                changes,
                ai_summary,
                output
            )
            self._log(f"报告已生成: {report_path}")
            self._log("\n完成！")
            
            self.root.after(0, lambda: self.view_btn.config(state=tk.NORMAL))
            self.root.after(0, lambda: messagebox.showinfo("完成", f"分析完成！\n\n报告已保存至:\n{report_path}\n\n点击「查看 HTML 报告」按钮在浏览器中查看差异对比"))
            
        except Exception as e:
            self._log(f"错误: {e}")
            self.root.after(0, lambda: messagebox.showerror("错误", str(e)))
        finally:
            self.root.after(0, lambda: self.run_btn.config(state=tk.NORMAL))

def main():
    root = tk.Tk()
    app = DiffAnalyzerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
