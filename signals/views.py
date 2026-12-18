from django.shortcuts import render, get_object_or_404
from django.contrib.auth.models import User
from django.urls import reverse_lazy
from django.http import HttpResponse
from .models import News, Category
from .forms import ContactForm
from newsapp.custom_permissions import OnlyLoggedSuperUser
from django.views.generic import TemplateView, ListView, UpdateView, DeleteView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required, user_passes_test





# Create your views here.
def news_list(request):
    # news_list = News.objects.filter(status=News.Status.Published)
    news_list = News.published.all()
    context = {
        "news_list": news_list
    }
    return render(request, "news/news_list.html", context)


@login_required
def news_detail(request, news):
    news = get_object_or_404(News, slug=news, status=News.Status.Published)
    context = {
        "news":news
    }
    return render(request, 'news/news_detail.html', context)


@login_required
def homeView(request):
    news_list = News.published.all().order_by('-publish_time')[:10]
    categories = Category.objects.all()
    world_news = News.published.all().filter(category__name="World").order_by("-publish_time")[1:2]
    world_main = News.published.filter(category__name="World").order_by("-publish_time")[0]
    tech = News.published.all().filter(category__name="Technology").order_by("-publish_time")[:8]
    econ = News.published.all().filter(category__name="Economics").order_by("-publish_time")[:6]
    edu = News.published.all().filter(category__name="Education").order_by("-publish_time")[:3]
    sports = News.published.all().filter(category__name="Sports").order_by("-publish_time")[:2]
    finance = News.published.all().filter(category__name="Finance").order_by("-publish_time")[:4]


    context = {
        'news_list': news_list,
        "categories": categories,
        "world_news": world_news,
        "world_main": world_main,
        "tech" : tech,
        "econ" : econ,
        "edu" : edu,
        "sports" : sports,
        "finance" : finance,
    }

    return render(request, 'news/home.html', context)



#implementing homeView with class
class HomePageView(ListView):
    model = News
    template_name = 'news/home.html'
    context_object_name = 'news'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = self.model.objects.all()
        context['news_list'] = News.published.all().order_by('-publish_time')[:10]
        context['world_news'] = News.published.all().filter(category__name="World").order_by("-publish_time")[1:6]
        context['world_main'] = News.published.filter(category__name="World").order_by("-publish_time")[0]
        return context




# def contactPageView(request):
#     form = ContactForm(request.POST or None)
#     if request.method == "POST" and form.is_valid():
#         form.save()
#         return HttpResponse("<h2> Thanks for contacting us!")
#     context = {
#         "form": form
#     }
#     return render(request, 'news/contact.html', context)



class ContactPageView(TemplateView):
    template_name = 'news/contact.html'

    def get(self, request, *args, **kwargs):
        form = ContactForm()
        context = {
            'form': form
        }
        return render(request, 'news/contact.html', context)

    def post(self, request, *args, **kwargs):
        form = ContactForm(request.POST)
        if request.method == 'POST' and form.is_valid():
            form.save()
            return HttpResponse("<h2> Thanks for contacting us!</h2>")

        context = {
            "form": form
        }

        return render(request, 'news/contact.html', context)




def categoryPageView(request):
    context = {

    }
    return render(request, 'news/catagory.html', context)








def aboutusPageView(request):
    context = {

    }
    return render(request, 'news/about-us.html', context)





class BaseCategoryPageView(ListView):
    model = News

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Categories for footer
        context["categories"] = Category.objects.all()

        # Right sidebar
        context["sports"] = (
            News.published
            .filter(category__name="Sports")
            .order_by("-publish_time")[:2]
        )

        context["edu"] = (
            News.published
            .filter(category__name="Education")
            .order_by("-publish_time")[:3]
        )


        return context


class WorldPageView(BaseCategoryPageView):
    template_name = "news/world.html"
    context_object_name = "world_news"

    def get_queryset(self):
        return News.published.filter(
            category__name="World"
        ).order_by("-publish_time")


class TechPageView(BaseCategoryPageView):
    template_name = "news/tech.html"
    context_object_name = "tech_news"

    def get_queryset(self):
        return News.published.filter(
            category__name="Technology"
        ).order_by("-publish_time")


class EconPageView(BaseCategoryPageView):
    template_name = "news/econ.html"
    context_object_name = "econ_news"

    def get_queryset(self):
        return News.published.filter(
            category__name="Economics"
        ).order_by("-publish_time")


class EduPageView(BaseCategoryPageView):
    template_name = "news/edu.html"
    context_object_name = "edu_news"

    def get_queryset(self):
        return News.published.filter(
            category__name="Education"
        ).order_by("-publish_time")


class SportsPageView(BaseCategoryPageView):
    template_name = "news/sports.html"
    context_object_name = "sports_news"

    def get_queryset(self):
        return News.published.filter(
            category__name="Sports"
        ).order_by("-publish_time")


class FinancePageView(BaseCategoryPageView):
    template_name = "news/finance.html"
    context_object_name = "finance_news"

    def get_queryset(self):
        return News.published.filter(
            category__name="Finance"
        ).order_by("-publish_time")




class NewsUpdateView(OnlyLoggedSuperUser, UpdateView):
    model = News
    fields = ('title', 'body', 'image', 'category', 'status',)
    template_name = 'crud/news_edit.html' 



class NewsDeleteView(OnlyLoggedSuperUser, DeleteView):
    model = News
    template_name = 'crud/news_delete.html'
    success_url = reverse_lazy('home_page')



class NewsCreateView(OnlyLoggedSuperUser, CreateView):
    model = News
    template_name = 'crud/news_create.html'
    fields = ('title', 'slug', 'body', 'image', 'category', 'status')


@login_required
@user_passes_test(lambda u:u.is_superuser)
def admin_page(request):
    admin_users = User.objects.filter(is_superuser=True)

    context = {
        'admin_users': admin_users
    }
    return render(request, 'pages/admin_page.html', context)






# class WorldPageView(ListView):
#     model = News
#     template_name = 'news/world.html'
#     context_object_name = 'world_news'

#     def get_queryset(self):
#         news = self.model.published.all().filter(category__name="World")
#         return news


# class TechPageView(ListView):
#     model = News
#     template_name = 'news/tech.html'
#     context_object_name = 'tech_news'

#     def get_queryset(self):
#         news = self.model.published.all().filter(category__name="Technology")
#         return news


# class EconPageView(ListView):
#     model = News
#     template_name = 'news/econ.html'
#     context_object_name = 'econ_news'

#     def get_queryset(self):
#         news = self.model.published.all().filter(category__name="Economics")
#         return news


# class EduPageView(ListView):
#     model = News
#     template_name = 'news/edu.html'
#     context_object_name = 'edu_news'

#     def get_queryset(self):
#         news = self.model.published.all().filter(category__name="Education")
#         return news


# class SportsPageView(ListView):
#     model = News
#     template_name = 'news/sports.html'
#     context_object_name = 'sports_news'

#     def get_queryset(self):
#         news = self.model.published.all().filter(category__name="Sports")
#         return news


# class FinancePageView(ListView):
#     model = News
#     template_name = 'news/finance.html'
#     context_object_name = 'finance_news'

#     def get_queryset(self):
#         news = self.model.published.all().filter(category__name="Finance")
#         return news