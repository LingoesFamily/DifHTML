import openai

def summarize_diff(html_diff, file1_path, file2_path, api_key):
    """
    使用DeepSeek API对HTML差异进行智能总结
    返回: 总结文本
    """
    client = openai.OpenAI(
        api_key=api_key,
        base_url="https://api.deepseek.com/v1"
    )
    
    # 提取HTML中的文本差异信息（简化版）
    diff_text = html_diff[:5000]  # 限制长度避免超出token限制
    
    prompt = f"""请分析以下两个HTML文件的差异并给出简洁总结：

文件1: {file1_path}
文件2: {file2_path}

差异内容（部分）:
{diff_text}

请用中文总结主要差异点。"""

    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=500
    )
    
    return response.choices[0].message.content
