from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.template.response import TemplateResponse
from django.db.models import Q

from wagtail.models import Page

# Import specific page models for better search
from blog.models import BlogPage
from jot.models import JotPage
from note.models import NotePage
from home.models import HomePage

# To enable logging of search queries for use with the "Promoted search results" module
# <https://docs.wagtail.org/en/stable/reference/contrib/searchpromotions.html>
# uncomment the following line and the lines indicated in the search function
# (after adding wagtail.contrib.search_promotions to INSTALLED_APPS):

# from wagtail.contrib.search_promotions.models import Query


def search(request):
    search_query = request.GET.get("query", None)
    page = request.GET.get("page", 1)

    # Search
    if search_query:
        # Use Django ORM for better Chinese text support with icontains
        # This works better for Chinese than Wagtail's default search backend

        # Collect page IDs from different page types
        # We can't use UNION directly because different models have different columns
        page_ids = set()

        # Search BlogPage - title and intro (intro is CharField)
        blog_q = Q(title__icontains=search_query) | Q(intro__icontains=search_query)
        blog_ids = BlogPage.objects.live().filter(blog_q).values_list('id', flat=True)
        page_ids.update(blog_ids)

        # Search JotPage - title and body (body is TextField)
        jot_q = Q(title__icontains=search_query) | Q(body__icontains=search_query)
        jot_ids = JotPage.objects.live().filter(jot_q).values_list('id', flat=True)
        page_ids.update(jot_ids)

        # Search NotePage - title, intro, and body (all are text fields)
        note_q = Q(title__icontains=search_query) | Q(intro__icontains=search_query) | Q(body__icontains=search_query)
        note_ids = NotePage.objects.live().filter(note_q).values_list('id', flat=True)
        page_ids.update(note_ids)

        # Search HomePage - title only (body is RichTextField, skip for now)
        home_q = Q(title__icontains=search_query)
        home_ids = HomePage.objects.live().filter(home_q).values_list('id', flat=True)
        page_ids.update(home_ids)

        # Search other pages by title only
        other_ids = Page.objects.live().exclude(
            content_type__model__in=['blogpage', 'jotpage', 'notepage', 'homepage']
        ).filter(title__icontains=search_query).values_list('id', flat=True)
        page_ids.update(other_ids)

        # Get all matching pages using the collected IDs
        if page_ids:
            search_results = Page.objects.live().filter(id__in=page_ids).order_by('-first_published_at')
        else:
            search_results = Page.objects.none()

        # To log this query for use with the "Promoted search results" module:

        # query = Query.get(search_query)
        # query.add_hit()

    else:
        search_results = Page.objects.none()

    # Pagination
    paginator = Paginator(search_results, 10)
    try:
        search_results = paginator.page(page)
    except PageNotAnInteger:
        search_results = paginator.page(1)
    except EmptyPage:
        search_results = paginator.page(paginator.num_pages)

    return TemplateResponse(
        request,
        "search/search.html",
        {
            "search_query": search_query,
            "search_results": search_results,
        },
    )
