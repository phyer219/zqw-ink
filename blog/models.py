from django import forms
from django.db import models
from django.utils import timezone

from modelcluster.fields import ParentalKey, ParentalManyToManyField
from modelcluster.contrib.taggit import ClusterTaggableManager
from taggit.models import TaggedItemBase

from wagtail.models import Page, Orderable
from wagtail.fields import RichTextField
from wagtail.admin.panels import FieldPanel, MultiFieldPanel
from wagtail.snippets.models import register_snippet


class BlogIndexPage(Page):
    """
    Database structure:
    1. page_ptr_id: integer, pk, foreign key
    2. intro: text

    它的 children 记录在数据库中 wagtailcore_page 表的 path 字段,
    如: 根页面 path="0001", 子页面 path="00010001"
    """
    intro = RichTextField(blank=True)
    subpage_types = ['blog.BlogPage'] # 在后台创建子对象时, 用 blog.BlogPage
    def get_context(self, request):
        context = super().get_context(request)
        blogpages = self.get_children().live().order_by('-first_published_at')
        context['blogpages'] = blogpages
        return context
    content_panels = Page.content_panels + ["intro"]


class BlogTagIndexPage(Page):
    """
    Database structure:
    Only one page_ptr_id field.
    """
    def get_context(self, request):
        # Filter by tag
        tag = request.GET.get('tag')
        blogpages = BlogPage.objects.filter(tags__name=tag)

        # Update template context
        context = super().get_context(request)
        context['blogpages'] = blogpages
        return context


class BlogPageTag(TaggedItemBase):
    """
    自定义中间表，连接 BlogPage的表和 taggit_tag 表。

    ParentalKey 可以理解为「支持父子嵌套保存的 ForeignKey」
    用法类似 models.ForeignKey, 支持在 Wagtail 后台里，父对象还没保存到数据库时，就先一起编辑和保存子对象

    在数据库里：
    生成一个表，名为 blog_blogpagetag。它有以下几个 column
    1. id, primary key, 自增整数。
    2. content_object_id, 整数。
       外键，连接到 blog_blogpage 的 page_ptr_id column (pk)
       即 BlogPage 模型。
    3. tag_id, integer, foreign key,
       references to table `taggit_tag`, column `id`(pk)

    `on_delete=models.CASCADE` 是 ORM(Object-Relational Mapping) 层面的约束, 当父表里的item 删除时, 这个中间表里的item也删除.
    """
    content_object = ParentalKey(
        'BlogPage',
        related_name='tagged_items',
        on_delete=models.CASCADE
    )


class BlogPage(Page):
    """
    这会在数据库里定义一个名为 blog_blogpage 的 table, 有以下几个column:
    1. page_ptr_id, primary key, integer
                    foreign key, refer to wagtailcore_page (id)
    2. date, DATE
    3. intro, VARCHAR (250)
    4. body, TEXT
    5. category_id, foreign key, refer to blog_blogcategory (id)
    6. time, TIME
    comments:
    1. ptr: pointer 因为 BlogPage 继承自 Page, 所以数据库中也有相应的结构, 那就是
       pk page_ptr_id 会指向父类 Page 对应的表 wagtailcore_page 的 pk.
       所以一个BlogPage 的 item 会同时在 blog_blogpage 和 wagtailcore_page 里创建
       一个 record/row, 并且二者 pk 的值相同, 而且子类的 pk 同时是一个 foreign key,
       指向父类的pk.
       比如 title 这个属性在 blog_blogpage 表中就没有对应的 column, 它存在于
       wagtailcore_page 表中
    2. blog_blogpage 表本身没有 tag 的相关 column.
       查询一篇文章的tag时,会在中间表里查询content_object_id==文章的pk的记录,然后再在taggit_tag 表里查找相应的tag
    """
    date = models.DateField("Post date", default=timezone.now)
    time = models.TimeField("Post time", default=timezone.now,
                            blank=True, null=True)
    intro = models.CharField(max_length=250, blank=True)
    body = RichTextField(blank=True)

    # ClusterTaggableManager 用于处理 tag 的 many to many 的关系
    # Cluster是说实现了, 在后台编辑时, 可以一起编辑保存多个对象, 一起保存.
    # TaggableManager 是说它会带有许多其它 many to many 关系所没有的一些好用的 API,
    # 比如:
    #  - page.tags.add("python") 时, 如果 Tag 不存在就自动建.
    #  - 所有页面、模型共用一张 taggit_tag，复用“标签词表”.
    #  - 方便的查询语法：BlogPage.objects.filter(tags__name="python") 等。
    tags = ClusterTaggableManager(through=BlogPageTag, blank=True)

    # 多对一的关系, 所以用 foreignkey 就可以实现
    # `related_name='blogpages'` 只在 orm 层面体现, 不在数据库中体现. 比如:
    #   - 从 BlogCategory 实例出发：category.blogpages.all()；
    #   - 如果不写 related_name，默认名字会是 blogpage_set。
    # `on_delete=models.SET_NULL`, 当分类被删除时, 此 column 设为 null.
    category = models.ForeignKey(
        'blog.BlogCategory',
        null=True,
        blank=False,
        on_delete=models.SET_NULL,
        related_name='blogpages'
        )

    content_panels = Page.content_panels + [
        MultiFieldPanel(
            [
                "date",
                "time",
                FieldPanel("category", widget=forms.RadioSelect),
                "tags"
             ],
            heading="Blog information"
            ),
        "body"
        ]


@register_snippet
class BlogCategory(models.Model):
    name = models.CharField(max_length=255)
    intro = RichTextField(blank=True)
    panels = ["name", "intro"]

    def __str__(self):
        """在后台会显示时, 会显示这个 name"""
        return self.name

    class Meta:
        """指定复数形式."""
        verbose_name_plural = 'BlogCategory'