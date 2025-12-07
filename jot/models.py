from django import forms
from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from modelcluster.fields import ParentalKey, ParentalManyToManyField
from modelcluster.contrib.taggit import ClusterTaggableManager
from taggit.models import TaggedItemBase

from wagtail.models import Page, Orderable
from wagtail.fields import RichTextField
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.snippets.models import register_snippet



class JotIndexPage(Page):
    intro = RichTextField(blank=True)
    subpage_types = ['jot.JotPage']
    def get_context(self, request):
        context = super().get_context(request)
        jotpages = self.get_children().live().order_by('-first_published_at')
        context['jotpages'] = jotpages
        return context
    content_panels = Page.content_panels + ["intro"]


class JotPageTag(TaggedItemBase):
    content_object = ParentalKey(
        'JotPage',
        related_name='tagged_items',
        on_delete=models.CASCADE
    )


class JotPage(Page):
    date = models.DateField("Jot date", default=timezone.now)
    time = models.TimeField("Jot time", default=timezone.now)
    body = models.TextField(blank=True)
    tags = ClusterTaggableManager(through=JotPageTag, blank=True)

    def clean(self):
        super().clean()
        time_now_str = timezone.now().strftime("%Y-%m-%d-%H-%M-%S")
        self.title = time_now_str
        self.slug = time_now_str

        # 1. 检查 body 字段是否为空
        is_body_empty = not self.body.strip() if self.body else True

        # 2. 检查 gallery_images 是否为空
        # 使用 related_name 来查询是否有任何关联的图片记录
        # .exists() 是最高效的检查方式
        is_images_empty = not self.gallery_images.exists()

        # 3. 如果两者都为空，抛出验证错误
        if is_body_empty and is_images_empty:
            raise ValidationError({
                # 将错误信息关联到 body 字段，使其显示在 body 字段旁边
                'body': ValidationError(
                    "帖子主体（Body）和图集（Gallery Images）不能同时为空。请至少提供文本或一张图片。",
                    code='neither_text_nor_image'
                )
            })

    content_panels = [
        MultiFieldPanel(
            ["date", "time", "tags"],
            heading="Jot information"
        ),
        "body",
        "gallery_images"
    ]
    promote_panels = []


class JotPageGalleryImage(Orderable):
    page = ParentalKey(JotPage, on_delete=models.CASCADE, related_name='gallery_images')
    image = models.ForeignKey(
        'wagtailimages.Image', on_delete=models.CASCADE, related_name='+'
    )
    caption = models.CharField(blank=True, max_length=250)

    panels = ["image", "caption"]

