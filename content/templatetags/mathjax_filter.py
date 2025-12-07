from django import template
from django.utils.safestring import mark_safe
from wagtail.rich_text import expand_db_html
import re

register = template.Library()


@register.filter(name="richtext_mathjax")
def richtext_mathjax(value):
    """
    对 Wagtail RichTextField 应用 richtext 过滤器，同时保护 MathJax 的 $$ 分隔符。

    参考 markdown_math_escape 的思路：
    1. 在处理之前保护数学表达式
    2. 应用 richtext 处理
    3. 恢复数学表达式，并修复被 <p> 标签分隔的问题

    用法：{{ page.body|richtext_mathjax }}
    """
    if not value:
        return ""

    # 获取原始 HTML 字符串
    raw_html = str(value)

    # 步骤1: 保护数学表达式块（参考 markdown_math_escape 的思路）
    # 匹配 $$...$$ 块（可能跨多行，可能被 HTML 标签分隔）
    # 使用占位符保护整个数学块
    math_blocks = []
    placeholder_template = "___MATHJAX_BLOCK_{}___"

    def protect_math_block(match):
        """保护数学块，返回占位符"""
        block_id = len(math_blocks)
        # 保存整个匹配的内容（包括可能的 HTML 标签）
        math_blocks.append(match.group(0))
        return placeholder_template.format(block_id)

    # 先匹配被 <p> 标签分隔的 $$ 块：<p>$$</p>...内容...<p>$$</p>
    protected_html = re.sub(
        r'<p[^>]*>\s*\$\$\s*</p>\s*(.*?)\s*<p[^>]*>\s*\$\$\s*</p>',
        protect_math_block,
        raw_html,
        flags=re.DOTALL | re.IGNORECASE
    )

    # 再匹配连续的 $$...$$ 块（没有被 <p> 标签分隔的）
    protected_html = re.sub(
        r'\$\$.*?\$\$',
        protect_math_block,
        protected_html,
        flags=re.DOTALL
    )

    # 步骤2: 应用 richtext 过滤器（expand_db_html）
    # 这会处理 Wagtail 的 embed 标签等，但不会影响我们的占位符
    html = expand_db_html(protected_html)

    # 步骤3: 恢复数学块，并修复被 <p> 标签分隔的问题
    for i, math_block in enumerate(math_blocks):
        placeholder = placeholder_template.format(i)
        placeholder_pattern = re.escape(placeholder)

        # 提取数学内容
        math_content = math_block.strip()

        # 如果是被 <p> 标签分隔的格式：<p>$$</p>...内容...<p>$$</p>
        p_match = re.match(
            r'<p[^>]*>\s*\$\$\s*</p>\s*(.*?)\s*<p[^>]*>\s*\$\$\s*</p>',
            math_content,
            flags=re.DOTALL | re.IGNORECASE
        )
        if p_match:
            # 提取中间的内容，移除 <p> 标签
            math_content = p_match.group(1)
            math_content = re.sub(r'</?p[^>]*>', '', math_content)
            math_content = math_content.strip()
        # 如果是连续的 $$...$$ 格式
        elif math_content.startswith('$$') and math_content.endswith('$$'):
            math_content = math_content[2:-2].strip()

        # 恢复后的数学块（干净的 $$...$$ 格式）
        restored_math = f'$${math_content}$$'

        # 替换占位符（可能被 <p> 标签包裹，因为 expand_db_html 可能又加了标签）
        html = re.sub(
            rf'<p[^>]*>\s*{placeholder_pattern}\s*</p>',
            restored_math,
            html,
            flags=re.IGNORECASE
        )
        # 如果占位符没有被包裹，直接替换
        html = html.replace(placeholder, restored_math)

    # 步骤4: 处理可能被 HTML 转义的 $ 符号
    html = html.replace('&#36;', '$')
    html = html.replace('&amp;#36;', '$')

    # 步骤5: 修复被 <p> 标签分隔的 $$（处理步骤1没捕获到的情况）
    # 匹配 <p>$$</p>...内容...<p>$$</p> 的模式
    def fix_separated_math(match):
        content = match.group(1)
        # 移除内容中的 <p> 和 </p> 标签
        content = re.sub(r'</?p[^>]*>', '', content)
        content = content.strip()
        return f'$${content}$$'

    html = re.sub(
        r'<p[^>]*>\s*\$\$\s*</p>\s*(.*?)\s*<p[^>]*>\s*\$\$\s*</p>',
        fix_separated_math,
        html,
        flags=re.DOTALL | re.IGNORECASE
    )

    return mark_safe(html)

