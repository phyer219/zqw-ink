from django import template  # noqa: E401
from django.utils.safestring import mark_safe  # noqa: E401

import markdown as md  # noqa: E401
from markdown_math_escape import MathEscapeExtension

register = template.Library()  # noqa: E305

import re
from wagtail.rich_text import expand_db_html





@register.filter(name="markdown")
def markdown_filter(value, page=None):
    """
    将 Markdown 文本渲染为 HTML，用法类似 {{ body|markdown }}。

    以下内容来源于ChatGPT：
    Markdown 数学渲染中换行与 `$$` 匹配问题说明（精简版）

    1. 行尾空格的问题（例如 " $$   "）
    某些数学扩展在识别块数学公式时，会要求整行严格等于 "$$"。
    如果行首或行尾存在多余空格（如 " $$   "），这行会无法被识别为公式边界。
    在渲染前对每行做 rstrip() 可清除尾部空白字符，提高匹配的兼容性。

    2. 为什么要两步统一换行符
    浏览器提交 <textarea> 时会自动将换行转换为 CRLF，即 "\r\n"。
    为了让正则和 Markdown 扩展的解析行为一致，需要将所有换行标准化为 "\n"。
    标准做法是依次执行：
        "\r\n" → "\n"      （处理常见 CRLF）
        "\r"   → "\n"      （兜底处理孤立的回车符）
    这样最终文本只包含 "\n"，避免换行差异导致的解析问题。

    3. "\r\n" 如何导致无法识别结尾的 "$$"
    数学扩展常用正则检测整行的 "$$"，类似：
        ^\\$\\$$
    在 MULTILINE 模式中，行尾锚点 "$" 匹配的是换行符 "\n" 之前的位置。
    对于 "$$\n"，"$$" 后面直接就是 "\n"，因此能正确匹配。
    但对于 "$$\r\n"，行结构变为：
        $$  \r  \n
    其中 "\r" 是普通字符，不被视为换行。
    正则的 "$" 锚点只能匹配到 "\n" 前的位置，因此 "$$" 后的 "\r" 使得
    "$$" 不再紧邻行尾，导致整行无法匹配为公式边界。
    换行统一为 "\n" 后，即可恢复正常匹配。


    关于换行符：\n、\r、\r\n 的差异说明（精炼版）

    1. 三者不是同一种换行符。
    - \n  = LF (Line Feed)，表示“换行”。Unix / Linux / macOS 使用。
    - \r  = CR (Carriage Return)，表示“回车到行首”。旧式 Mac 使用。
    - \r\n = CR + LF，表示“回车并换行”。Windows 和 HTML 表单使用。

    2. HTML <textarea> 提交内容时，浏览器会强制将所有换行变为 \r\n，
    所以来自 Wagtail / Django Admin 的文本一般都含有 \r\n。

    3. 在 Python 中：
    - \n 被视为换行符；
    - \r 是普通字符，不被视为换行；
    - \r\n 是两个字符（CR + LF），需要手动转换为 \n 才能与 Unix 风格一致。

    4. 在正则表达式（re.MULTILINE）中：
    - 行首 ^ 与行尾 $ 只基于 \n 判断；
    - \r 不会被视为换行，因此 "$$\r\n" 中的 \r 会阻断 "$$" 与行尾的匹配，
        导致 "$$" 行无法识别为公式块的结束。

    5. 因此，进行 Markdown 数学解析前，必须将所有换行统一为 \n，
    即依次执行：value.replace("\r\n", "\n").replace("\r", "\n")，
    以确保解析行为一致，避免块公式识别失败。
    """
    if value is None:
        return ""
    # 如果是 Wagtail 的 RichTextField，先取原始字符串
    value = str(value)

    # ---------- 1) 构造 name -> image_id 映射 ----------
    name_to_image_id = {}
    if page is not None and hasattr(page, "images"):
        # page.images 来自 NotePageImage 的 related_name="images"
        for binding in page.images.all():
            if binding.image_id and binding.name:
                name_to_image_id[binding.name] = binding.image_id
    # ---------- 1.5) 构造 name -> document 映射（用于 svg 文件渲染为 <img>） ----------
    name_to_doc = {}
    if page is not None and hasattr(page, "documents"):
        for binding in page.documents.all():
            # binding.document 通常是 Wagtail 的 Document 实例
            if getattr(binding, "document", None) and binding.name:
                name_to_doc[binding.name] = binding.document
    # ---------- 2) 把 Markdown 图片 ![alt](./name) 替换成 <embed ...> ----------
    # 如果有 image 或 document 映射，则处理 Markdown 图片语法
    if name_to_image_id or name_to_doc:
        pattern = re.compile(r'!\[(?P<alt>[^\]]*)\]\(\./(?P<name>[^)]+)\)')


        def repl(m):
            alt = m.group("alt")
            name = m.group("name")
            # 优先使用 page.images 中配置的 image（Wagtail Image embed）
            image_id = name_to_image_id.get(name)
            if image_id:
                return (
                    f'<embed embedtype="image" id="{image_id}" '
                    f'alt="{alt}" format="left" />'
                )
            # 其次，如果有同名的 document 并且是 SVG，则直接渲染为 <img src="...">。
            doc = name_to_doc.get(name)
            if doc is not None:
                # 检查文件名或 file 字段是否以 .svg 结尾
                file_name = ""
                try:
                    file_name = getattr(doc, "file").name or ""
                except Exception:
                    file_name = ""
                if file_name.lower().endswith(".svg"):
                    # 使用 document 的文件 URL 作为 src；Wagtail 的 file 字段通常有 url 属性
                    src = getattr(doc, "file").url
                    return f'<img src="{src}" alt="{alt}" />'
            # 没有找到合适的映射就原样返回
            return m.group(0)

        value = pattern.sub(repl, value)



# ---------- 2) 文件映射：把 [label](./name) 变成 document embed ----------
    name_to_doc_id = {}
    if page is not None and hasattr(page, "documents"):
        for binding in page.documents.all():
            if binding.document_id and binding.name:
                name_to_doc_id[binding.name] = binding.document_id

    if name_to_doc_id:
        # 注意：前面不要有 '!'，否则会和图片语法冲突
        doc_pattern = re.compile(
            r'(?<!\!)\[(?P<label>[^\]]*)\]\(\./(?P<name>[^)]+)\)'
        )

        def doc_repl(m):

            label = m.group("label") or m.group("name")
            name = m.group("name")
            doc_id = name_to_doc_id.get(name)
            print('==========================', label, name, name_to_doc_id)
            if not doc_id:
                return m.group(0)
            return f'<a linktype="document" id="{doc_id}">{label}</a>'

        value = doc_pattern.sub(doc_repl, value)
    print('$$$$$$$$$$$$$$$$$$$$$$$$$$$', value)
    # 关键：统一换行符，去掉行尾空格
    # 1) \r\n -> \n, \r -> \n
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    # 2) 每行 rstrip，避免形如 " $$   " 这样的情况
    lines = [line.rstrip() for line in value.split("\n")]
    value = "\n".join(lines)
    md_html = md.markdown(
        value,
        extensions=[
            "tables",
            "fenced_code",
            MathEscapeExtension(delimiters="dollers"),
            'markdown.extensions.meta'
        ],
        output_format="html5",
    )
    # ---------- 4) 展开 <embed> 为真正的 <img>，触发 Wagtail 压缩+缓存 ----------
    final_html = expand_db_html(md_html)
    return mark_safe(final_html)