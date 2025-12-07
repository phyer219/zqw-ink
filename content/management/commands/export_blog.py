import os
from django.core.management.base import BaseCommand
from django.conf import settings
from wagtail.models import Page

from blog.models import BlogPage
from wagtail.rich_text import RichText
from django.core.management import call_command
from wagtail.images import get_image_model
import os


class Command(BaseCommand):
    help = "Export all BlogPage as standalone HTML files"

    def add_arguments(self, parser):
        parser.add_argument("output_dir", type=str)

    def handle(self, *args, **options):
        output_dir = options["output_dir"]
        os.makedirs(output_dir)

        pages = BlogPage.objects.live().public()


        for page in pages:

            filename = f"{page.slug}.html"
            filepath = os.path.join(output_dir, filename)

            html = self.render_page(page)

            with open(filepath, "w", encoding="utf-8") as f:
                f.write(html)

            self.stdout.write(f"Exported: {filepath}")

        # export image database table
        images_path = os.path.join(output_dir, "images_db.json")
        self.stdout.write(f"Exporting image database to {images_path} ...")
        call_command("dumpdata", get_image_model()._meta.label_lower, output=images_path)


    def render_page(self, page):
        raw_body = page.body
        rendered_body = RichText(raw_body)
        return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>{page.title}</title>
</head>
<body>
<h1 id='title'>{page.title}</h1>
<p id="date">{page.date.isoformat()}</p>
<p id="time">{page.time.isoformat() if page.time else ""}</p>
<p id="tags">{", ".join(tag.name for tag in page.tags.all()) or ""}</p>
<p id="category">{page.category}</p>

<div id="body-preview">
{rendered_body}  <!-- For preview -->
</div>

<textarea id="body-raw" style="display:none;">{raw_body}</textarea>

</body>
</html>"""
