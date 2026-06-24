import os
import html
import hashlib
from datetime import datetime

def get_file_info(filepath):
    """获取文件详细信息"""
    stat = os.stat(filepath)
    
    # 计算 MD5
    md5_hash = hashlib.md5()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b''):
            md5_hash.update(chunk)
    
    # 文件大小
    size = stat.st_size
    if size < 1024:
        size_str = f"{size} B"
    elif size < 1024 * 1024:
        size_str = f"{size / 1024:.2f} KB"
    else:
        size_str = f"{size / (1024 * 1024):.2f} MB"
    
    # 时间信息
    created = datetime.fromtimestamp(stat.st_ctime).strftime("%Y-%m-%d %H:%M:%S")
    modified = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
    accessed = datetime.fromtimestamp(stat.st_atime).strftime("%Y-%m-%d %H:%M:%S")
    
    return {
        'name': os.path.basename(filepath),
        'path': filepath,
        'size': size_str,
        'created': created,
        'modified': modified,
        'accessed': accessed,
        'md5': md5_hash.hexdigest()
    }

def detect_tech_stack(filepath):
    """通过 AI 归纳检测技术栈（简单规则匹配）"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read().lower()
    
    techs = []
    
    # 框架检测
    if 'react' in content or 'jsx' in content:
        techs.append('React')
    if 'vue' in content or 'v-bind' in content or 'v-if' in content:
        techs.append('Vue')
    if 'angular' in content or 'ng-' in content:
        techs.append('Angular')
    if 'jquery' in content or '$(' in content:
        techs.append('jQuery')
    if 'bootstrap' in content:
        techs.append('Bootstrap')
    if 'tailwind' in content:
        techs.append('Tailwind CSS')
    if 'webpack' in content:
        techs.append('Webpack')
    if 'typescript' in content or '.ts' in content:
        techs.append('TypeScript')
    if 'sass' in content or '.scss' in content:
        techs.append('Sass')
    if 'less' in content:
        techs.append('Less')
    if 'node' in content or 'npm' in content:
        techs.append('Node.js')
    if 'django' in content:
        techs.append('Django')
    if 'flask' in content:
        techs.append('Flask')
    if 'spring' in content:
        techs.append('Spring')
    if 'laravel' in content:
        techs.append('Laravel')
    
    # 如果没有检测到任何技术栈
    if not techs:
        if '<html' in content:
            techs.append('HTML/CSS/JS')
        else:
            techs.append('未知')
    
    return ', '.join(techs)

def generate_markdown_report(file1_path, file2_path, changes, ai_summary, output_path):
    """
    生成简洁的 Markdown 差异报告
    包含文件信息、AI 总结、差异详情
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # 获取文件信息
    info1 = get_file_info(file1_path)
    info2 = get_file_info(file2_path)
    
    # 检测技术栈
    tech1 = detect_tech_stack(file1_path)
    tech2 = detect_tech_stack(file2_path)
    
    added_count = sum(1 for c in changes if c["type"] == "added")
    deleted_count = sum(1 for c in changes if c["type"] == "deleted")
    
    md_lines = []
    md_lines.append(f"# {info1['name']} → {info2['name']} 差异报告")
    md_lines.append(f"")
    md_lines.append(f"**生成时间**: {timestamp}")
    md_lines.append(f"**总差异**: {len(changes)} 处（新增 {added_count}，删除 {deleted_count}）")
    md_lines.append(f"")
    md_lines.append(f"---")
    md_lines.append(f"")
    
    # 文件信息
    md_lines.append(f"## 文件信息")
    md_lines.append(f"")
    md_lines.append(f"| 属性 | {info1['name']} | {info2['name']} |")
    md_lines.append(f"|------|------|------|")
    md_lines.append(f"| 文件大小 | {info1['size']} | {info2['size']} |")
    md_lines.append(f"| 创建时间 | {info1['created']} | {info2['created']} |")
    md_lines.append(f"| 修改时间 | {info1['modified']} | {info2['modified']} |")
    md_lines.append(f"| 最后访问 | {info1['accessed']} | {info2['accessed']} |")
    md_lines.append(f"| MD5 | `{info1['md5']}` | `{info2['md5']}` |")
    md_lines.append(f"| 技术栈 | {tech1} | {tech2} |")
    md_lines.append(f"")
    md_lines.append(f"---")
    md_lines.append(f"")
    
    # AI 总结
    if ai_summary and ai_summary not in ("（未启用AI总结）", "（AI总结失败，请检查API Key和网络连接）"):
        md_lines.append(f"## AI 总结")
        md_lines.append(f"")
        md_lines.append(f"{ai_summary}")
        md_lines.append(f"")
        md_lines.append(f"---")
        md_lines.append(f"")
    
    # 差异详情
    if not changes:
        md_lines.append(f"## 差异详情")
        md_lines.append(f"")
        md_lines.append(f"两个文件完全一致，没有发现差异。")
    else:
        md_lines.append(f"## 差异详情")
        md_lines.append(f"")
        md_lines.append(f"| 类型 | 原文行号 | 对照行号 | 内容 |")
        md_lines.append(f"|:----:|:--------:|:--------:|:-----|")
        
        for change in changes:
            content_escaped = html.escape(change['content'])
            if change['type'] == 'deleted':
                type_badge = "删除"
                line1 = change['line_num1']
                line2 = "-"
            else:
                type_badge = "新增"
                line1 = "-"
                line2 = change['line_num2']
            
            # 使用 HTML 不换行标签防止内容换行
            content_md = f"<code>{content_escaped}</code>"
            
            md_lines.append(f"| {type_badge} | {line1} | {line2} | {content_md} |")
        
        md_lines.append(f"")
    
    md_lines.append(f"---")
    md_lines.append(f"*报告由 HTML Diff Analyzer 自动生成*")
    
    md_content = "\n".join(md_lines)
    
    os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(md_content)
    
    return output_path
