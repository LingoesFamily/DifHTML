import os
import argparse
from diff_engine import generate_html_diff
from ai_summarizer import summarize_diff
from report_generator import generate_markdown_report
from config import DEEPSEEK_API_KEY

def main():
    parser = argparse.ArgumentParser(description='HTML文件差异对比与AI总结工具')
    parser.add_argument('file1', help='第一个HTML文件路径')
    parser.add_argument('file2', help='第二个HTML文件路径')
    parser.add_argument('--output', '-o', default='outputs/summary.md', 
                        help='输出Markdown报告路径')
    parser.add_argument('--no-ai', action='store_true', 
                        help='跳过AI总结（仅生成HTML对比）')
    args = parser.parse_args()
    
    # 创建输出目录
    os.makedirs(os.path.dirname(args.output) or 'outputs', exist_ok=True)
    
    # 1. 生成HTML差异对比
    print("📊 正在生成HTML差异对比...")
    html_diff, changes = generate_html_diff(
        args.file1, 
        args.file2,
        output_path='outputs/diff_report.html'
    )
    print(f"✅ HTML对比已生成: outputs/diff_report.html")
    print(f"发现 {len(changes)} 处差异")
    
    # 2. AI总结（可选）
    ai_summary = ""
    if not args.no_ai and DEEPSEEK_API_KEY:
        print("🤖 正在调用DeepSeek API进行智能总结...")
        try:
            ai_summary = summarize_diff(
                html_diff, 
                args.file1, 
                args.file2,
                DEEPSEEK_API_KEY
            )
            print("✅ AI总结完成")
        except Exception as e:
            print(f"⚠️ AI总结失败: {e}")
            ai_summary = "（AI总结失败，请检查API Key和网络连接）"
    elif not DEEPSEEK_API_KEY:
        print("⚠️ 未配置DEEPSEEK_API_KEY，跳过AI总结")
        ai_summary = "（未配置API Key，跳过AI总结）"
    
    # 3. 生成Markdown报告
    print(" 正在生成Markdown报告...")
    report_path = generate_markdown_report(
        args.file1, 
        args.file2, 
        changes,
        ai_summary,
        args.output
    )
    print(f"✅ 报告已生成: {report_path}")
    print("\n🎉 完成！打开以下文件查看结果：")
    print(f"   - Markdown报告: {report_path}")
    print(f"   - HTML对比: outputs/diff_report.html")

if __name__ == "__main__":
    main()