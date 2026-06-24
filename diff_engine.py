import difflib
import os
import html
import hashlib
from datetime import datetime

def read_file(filepath):
    """读取文件内容，返回行列表"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.readlines()

def generate_html_diff(file1_path, file2_path, output_path=None):
    """
    生成两个文件的HTML对比报告
    返回: (HTML字符串, 差异列表)
    """
    lines1 = read_file(file1_path)
    lines2 = read_file(file2_path)
    
    file1_name = os.path.basename(file1_path)
    file2_name = os.path.basename(file2_path)
    
    # 使用 difflib 生成差异
    differ = difflib.Differ()
    diff_lines = list(differ.compare(lines1, lines2))
    
    # 收集差异信息（Word修订模式）
    changes = []
    line_num1 = 0
    line_num2 = 0
    
    for diff_line in diff_lines:
        if diff_line.startswith('  '):
            line_num1 += 1
            line_num2 += 1
        elif diff_line.startswith('- '):
            line_num1 += 1
            changes.append({
                'type': 'deleted',
                'line_num1': line_num1,
                'line_num2': '-',
                'content': diff_line[2:].rstrip(),
                'file': file1_name
            })
        elif diff_line.startswith('+ '):
            line_num2 += 1
            changes.append({
                'type': 'added',
                'line_num1': '-',
                'line_num2': line_num2,
                'content': diff_line[2:].rstrip(),
                'file': file2_name
            })
        elif diff_line.startswith('? '):
            continue
    
    # 生成并排对比HTML
    diff_obj = difflib.HtmlDiff()
    side_by_side_html = diff_obj.make_file(
        lines1,
        lines2,
        fromdesc=file1_name,
        todesc=file2_name,
        context=False,
        numlines=5
    )
    
    # 生成修订模式HTML
    revision_html = _generate_revision_html(changes, file1_name, file2_name)
    
    # 组合成完整的HTML页面
    full_html = _generate_full_html(side_by_side_html, revision_html, file1_path, file2_path, file1_name, file2_name, changes)
    
    if output_path:
        os.makedirs(os.path.dirname(output_path) or '.', exist_ok=True)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(full_html)
    
    return full_html, changes

def _generate_revision_html(changes, file1_name, file2_name):
    """生成Word修订模式的差异列表"""
    if not changes:
        return '<div class="no-changes">没有发现差异</div>'
    
    html_parts = []
    for change in changes:
        content_escaped = html.escape(change['content'])
        if change['type'] == 'deleted':
            html_parts.append(
                f'<div class="change-item deleted">'
                f'<span class="change-badge">删除</span>'
                f'<span class="change-line">第 {change["line_num1"]} 行</span>'
                f'<span class="change-file">[{file1_name}]</span>'
                f'<pre class="change-content">{content_escaped}</pre>'
                f'</div>'
            )
        else:
            html_parts.append(
                f'<div class="change-item added">'
                f'<span class="change-badge">新增</span>'
                f'<span class="change-line">第 {change["line_num2"]} 行</span>'
                f'<span class="change-file">[{file2_name}]</span>'
                f'<pre class="change-content">{content_escaped}</pre>'
                f'</div>'
            )
    
    return '\n'.join(html_parts)

def _get_file_info(filepath):
    """获取文件详细信息"""
    stat = os.stat(filepath)
    md5_hash = hashlib.md5()
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b''):
            md5_hash.update(chunk)
    size = stat.st_size
    if size < 1024:
        size_str = f"{size} B"
    elif size < 1024 * 1024:
        size_str = f"{size / 1024:.2f} KB"
    else:
        size_str = f"{size / (1024 * 1024):.2f} MB"
    created = datetime.fromtimestamp(stat.st_ctime).strftime("%Y-%m-%d %H:%M:%S")
    modified = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
    accessed = datetime.fromtimestamp(stat.st_atime).strftime("%Y-%m-%d %H:%M:%S")
    return {
        'name': os.path.basename(filepath),
        'size': size_str,
        'created': created,
        'modified': modified,
        'accessed': accessed,
        'md5': md5_hash.hexdigest()
    }

def _detect_tech_stack(filepath):
    """检测技术栈"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read().lower()
    techs = []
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
    if not techs:
        if '<html' in content:
            techs.append('HTML/CSS/JS')
        else:
            techs.append('未知')
    return ', '.join(techs)

def _generate_full_html(side_by_side_html, revision_html, file1_path, file2_path, file1_name, file2_name, changes):
    """生成完整的HTML对比页面"""
    change_count = len(changes)
    added_count = sum(1 for c in changes if c["type"] == "added")
    deleted_count = sum(1 for c in changes if c["type"] == "deleted")
    
    # 获取文件信息
    info1 = _get_file_info(file1_path)
    info2 = _get_file_info(file2_path)
    tech1 = _detect_tech_stack(file1_path)
    tech2 = _detect_tech_stack(file2_path)
    
    # 生成文件信息 HTML
    file_info_html = f'''
        <div class="file-info-container">
            <table class="file-info-table">
                <thead>
                    <tr>
                        <th>属性</th>
                        <th>{info1['name']}</th>
                        <th>{info2['name']}</th>
                    </tr>
                </thead>
                <tbody>
                    <tr><td>文件大小</td><td>{info1['size']}</td><td>{info2['size']}</td></tr>
                    <tr><td>创建时间</td><td>{info1['created']}</td><td>{info2['created']}</td></tr>
                    <tr><td>修改时间</td><td>{info1['modified']}</td><td>{info2['modified']}</td></tr>
                    <tr><td>最后访问</td><td>{info1['accessed']}</td><td>{info2['accessed']}</td></tr>
                    <tr><td>MD5</td><td><code>{info1['md5']}</code></td><td><code>{info2['md5']}</code></td></tr>
                    <tr><td>技术栈</td><td>{tech1}</td><td>{tech2}</td></tr>
                </tbody>
            </table>
        </div>
    '''
    
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <title>HTML 差异对比 - {file1_name} vs {file2_name}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: "Microsoft YaHei", "Segoe UI", sans-serif; background: #f5f5f5; }}
        
        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px 30px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        .header h1 {{ font-size: 24px; margin-bottom: 8px; }}
        .header .files {{ font-size: 14px; opacity: 0.9; }}
        .header .stats {{ margin-top: 10px; font-size: 13px; }}
        .header .stats span {{ 
            background: rgba(255,255,255,0.2); 
            padding: 3px 10px; 
            border-radius: 12px; 
            margin-right: 10px; 
        }}
        
        .tabs {{
            display: flex;
            background: white;
            border-bottom: 2px solid #e0e0e0;
            padding: 0 20px;
        }}
        .tab {{
            padding: 12px 24px;
            cursor: pointer;
            border: none;
            background: none;
            font-size: 15px;
            color: #666;
            border-bottom: 3px solid transparent;
            transition: all 0.3s;
        }}
        .tab:hover {{ color: #667eea; }}
        .tab.active {{ color: #667eea; border-bottom-color: #667eea; font-weight: 600; }}
        
        .tab-content {{ display: none; padding: 20px; }}
        .tab-content.active {{ display: block; }}
        
        /* 并排对比样式 */
        .side-by-side {{
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            overflow: hidden;
        }}
        .side-by-side table {{ width: 100%; border-collapse: collapse; }}
        .side-by-side th {{
            background: #f8f9fa;
            padding: 10px;
            text-align: center;
            font-weight: 600;
            border-bottom: 2px solid #e0e0e0;
        }}
        .side-by-side td {{
            padding: 4px 8px;
            font-family: "Consolas", "Courier New", monospace;
            font-size: 13px;
            vertical-align: top;
            border-bottom: 1px solid #f0f0f0;
        }}
        .side-by-side .diff_header {{ background: #f8f9fa; color: #666; width: 50px; text-align: right; }}
        .side-by-side .diff_next {{ background: #fff3cd; }}
        .side-by-side .diff_add {{ background: #d4edda; color: #155724; }}
        .side-by-side .diff_chg {{ background: #fff3cd; color: #856404; }}
        .side-by-side .diff_sub {{ background: #f8d7da; color: #721c24; }}
        
        /* 修订模式样式 */
        .revision-container {{
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            padding: 20px;
        }}
        .change-item {{
            padding: 12px 16px;
            margin-bottom: 10px;
            border-radius: 6px;
            border-left: 4px solid;
        }}
        .change-item.deleted {{
            background: #fff5f5;
            border-left-color: #e74c3c;
        }}
        .change-item.added {{
            background: #f0fff4;
            border-left-color: #27ae60;
        }}
        .change-badge {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 600;
            margin-right: 10px;
        }}
        .change-item.deleted .change-badge {{ background: #e74c3c; color: white; }}
        .change-item.added .change-badge {{ background: #27ae60; color: white; }}
        .change-line {{ color: #666; font-size: 13px; margin-right: 10px; }}
        .change-file {{ color: #999; font-size: 12px; }}
        .change-content {{
            margin-top: 8px;
            padding: 10px;
            background: rgba(0,0,0,0.03);
            border-radius: 4px;
            font-family: "Consolas", "Courier New", monospace;
            font-size: 13px;
            white-space: pre-wrap;
            word-break: break-all;
        }}
        .no-changes {{
            text-align: center;
            padding: 40px;
            color: #999;
            font-size: 16px;
        }}
        
        /* 文件信息样式 */
        .file-info-container {{
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.08);
            padding: 20px;
        }}
        .file-info-table {{
            width: 100%;
            border-collapse: collapse;
        }}
        .file-info-table th {{
            background: #f8f9fa;
            padding: 12px 16px;
            text-align: left;
            font-weight: 600;
            border-bottom: 2px solid #e0e0e0;
            color: #333;
        }}
        .file-info-table td {{
            padding: 10px 16px;
            border-bottom: 1px solid #f0f0f0;
            color: #555;
        }}
        .file-info-table td:first-child {{
            font-weight: 600;
            color: #333;
            width: 120px;
        }}
        .file-info-table code {{
            background: #f0f0f0;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-family: "Consolas", monospace;
        }}
        
        /* 覆盖 difflib 默认样式 */
        table.diff {{ width: 100% !important; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>HTML 文件差异对比报告</h1>
        <div class="files">{file1_name} <span style="margin:0 10px;">→</span> {file2_name}</div>
        <div class="stats">
            <span>共 {change_count} 处差异</span>
            <span>新增: {added_count}</span>
            <span>删除: {deleted_count}</span>
        </div>
    </div>
    
    <div class="tabs">
        <button class="tab active" onclick="switchTab('sidebyside', this)">并排对比</button>
        <button class="tab" onclick="switchTab('revision', this)">修订模式</button>
        <button class="tab" onclick="switchTab('fileinfo', this)">文件信息</button>
    </div>
    
    <div id="sidebyside" class="tab-content active">
        <div class="side-by-side">
            {side_by_side_html}
        </div>
    </div>
    
    <div id="revision" class="tab-content">
        <div class="revision-container">
            <h3 style="margin-bottom: 15px; color: #333;">差异详情（类似 Word 修订）</h3>
            {revision_html}
        </div>
    </div>
    
    <div id="fileinfo" class="tab-content">
        {file_info_html}
    </div>
    
    <script>
        function switchTab(tabId, btn) {{
            document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
            document.querySelectorAll('.tab').forEach(el => el.classList.remove('active'));
            document.getElementById(tabId).classList.add('active');
            btn.classList.add('active');
        }}
    </script>
</body>
</html>'''
