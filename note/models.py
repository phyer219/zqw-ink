from django.db import models

# Create your models here.
from django import forms
from django.db import models
from django.utils import timezone

from modelcluster.fields import ParentalKey, ParentalManyToManyField
from modelcluster.contrib.taggit import ClusterTaggableManager
from taggit.models import TaggedItemBase

from wagtail.models import Page, Orderable
from wagtail.fields import RichTextField
from wagtail.admin.panels import FieldPanel, MultiFieldPanel, InlinePanel
from wagtail.snippets.models import register_snippet
from wagtail.images.models import Image
from wagtail.documents.models import Document


class NoteIndexPage(Page):
    intro = models.TextField(blank=True)
    subpage_types = ['note.NotePage']
    def get_context(self, request):
        context = super().get_context(request)
        notepages = self.get_children().live().order_by('-first_published_at')
        context['notepages'] = notepages
        return context
    content_panels = Page.content_panels + ["intro"]


class NoteTagIndexPage(Page):
    def get_context(self, request):

        # Filter by tag
        tag = request.GET.get('tag')
        notepages = NotePage.objects.filter(tags__name=tag)

        # Update template context
        context = super().get_context(request)
        context['notepages'] = notepages
        return context


class NotePageTag(TaggedItemBase):
    content_object = ParentalKey(
        'NotePage',
        related_name='tagged_items',
        on_delete=models.CASCADE
    )


class NotePage(Page):
    date = models.DateField("Note date", default=timezone.now)
    time = models.TimeField("Note time", default=timezone.now, blank=True)
    intro = models.CharField(max_length=250, blank=True)
    body = models.TextField(blank=True)
    tags = ClusterTaggableManager(through=NotePageTag, blank=True)
    category = models.ForeignKey(
        'note.NoteCategory',
        null=True,
        blank=False,
        on_delete=models.SET_NULL,
        related_name='notepages'
        )

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            ["date", "time",
             FieldPanel("category", widget=forms.RadioSelect),
             "tags"],
            heading="Note information"
            ),
        "body",
        InlinePanel("images", label="Images"),
        InlinePanel('documents', label="Documents")
    ]


class NotePageImage(Orderable):
    """
    一篇 NotePage 下面可以绑定多张图片，每张图片起一个 name，
    方便在 Markdown 中用 ./name 来引用，再映射到具体 Image。
    """

    page = ParentalKey(
        "note.NotePage",
        on_delete=models.CASCADE,
        related_name="images",
    )
    name = models.CharField(
        max_length=255,
        help_text="在 Markdown 中使用的名字，例如 fig.jpg 或 fig1",
    )
    image = models.ForeignKey(
        "wagtailimages.Image",
        null=True,
        blank=False,
        on_delete=models.CASCADE,
        related_name="+",
    )

    panels = [
        FieldPanel("name"),
        FieldPanel("image"),
    ]


class NotePageDocument(Orderable):
    """
    一篇 NotePage 下面可以绑定多个文件，每个文件起一个 name，
    方便在 Markdown 中用 ./name 来引用，再映射到具体 Document。
    """
    page = ParentalKey(
        "note.NotePage",
        on_delete=models.CASCADE,
        related_name="documents",
    )
    name = models.CharField(
        max_length=255,
        help_text="在 Markdown 中使用的名字，例如 check.py 或 data.zip",
    )
    document = models.ForeignKey(
        Document,
        null=True,
        blank=False,
        on_delete=models.CASCADE,
        related_name="+",
    )

    panels = [
        FieldPanel("name"),
        FieldPanel("document"),
    ]


@register_snippet
class NoteCategory(models.Model):
    name = models.CharField(max_length=255)
    intro = models.TextField(blank=True)
    panels = ["name", "intro"]

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = 'NoteCategory'