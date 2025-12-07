import os
import pathlib
from bs4 import BeautifulSoup

from django.core.management.base import BaseCommand
from django.utils.dateparse import parse_date, parse_time

from wagtail.models import Page
from blog.models import BlogPage, BlogCategory, BlogIndexPage
from django.core.management import call_command



class Command(BaseCommand):
    help = "Import BlogPage HTML files exported by export_blog_html."

    def add_arguments(self, parser):
        parser.add_argument("input_dir", type=str)

    def handle(self, *args, **options):
        input_dir = pathlib.Path(options["input_dir"])
        if not input_dir.exists():
            self.stderr.write("Input directory does not exist.")
            return

        blog_index = BlogIndexPage.objects.first()

        # image database import
        images_path = input_dir / "images_db.json"
        if images_path.exists():
            self.stdout.write(f"Importing image database from {images_path} ...")
            call_command("loaddata", str(images_path))
        else:
            self.stdout.write("No images_db.json found, skip image DB import.")


        for html_file in input_dir.glob("*.html"):

            self.stdout.write(f"Importing {html_file} ...")

            soup = BeautifulSoup(html_file.read_text(encoding="utf-8"), "html.parser")

            # ----------- 解析结构 -----------

            title = soup.find(id="title").text.strip()

            date_str = soup.find(id="date").text.strip()
            date = parse_date(date_str)

            time_str = soup.find(id="time").text.strip()
            time = parse_time(time_str) if time_str else None

            tags_str = soup.find(id="tags").text.strip()
            tags_list = [t.strip() for t in tags_str.split(",") if t.strip()] if tags_str else []

            category_str = soup.find(id="category").text.strip()
            # 分类不存在则创建
            category, _ = BlogCategory.objects.get_or_create(name=category_str)


            raw_body = soup.find(id="body-raw").decode_contents()

            # ----------- 创建页面 -----------
            page = BlogPage(
                title=title,
                slug=html_file.stem,
                date=date,
                time=time,
                intro="",           # 如需解析 intro 可自行扩展
                category=category,
                body=raw_body,      # 使用原始 body，带 embed
            )

            # 添加页面到 index 下
            blog_index.add_child(instance=page)
            # ----------- 处理 tags -----------
            if tags_list:
                for tag in tags_list:
                    page.tags.add(tag)

            # 保存修订并发布
            page.save_revision().publish()

            self.stdout.write(f"Imported: {html_file.name}")
