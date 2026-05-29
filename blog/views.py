from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.utils.text import slugify

from .models import Post, Comment, Category, Profile
from .forms import (
    UserRegisterForm, UserUpdateForm, ProfileUpdateForm,
    PostForm, CommentForm, ReplyForm, SearchForm
)


# ─── Home / Post List ────────────────────────────────────────────────────────

class PostListView(ListView):
    model = Post
    template_name = 'blog/home.html'
    context_object_name = 'posts'
    paginate_by = 6

    def get_queryset(self):
        return Post.objects.select_related('author', 'category').order_by('-created_at')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        context['search_form'] = SearchForm()
        return context


# ─── Post Detail ─────────────────────────────────────────────────────────────

def post_detail(request, pk):
    post = get_object_or_404(Post.objects.select_related('author', 'category'), pk=pk)
    post.increment_views()

    top_level_comments = post.comments.filter(parent=None).prefetch_related('replies__author', 'author')

    comment_form = CommentForm()
    reply_forms = {comment.id: ReplyForm(prefix=f'reply_{comment.id}') for comment in top_level_comments}

    if request.method == 'POST':
        if 'comment_submit' in request.POST:
            comment_form = CommentForm(request.POST)
            if comment_form.is_valid():
                comment = comment_form.save(commit=False)
                comment.post = post
                if request.user.is_authenticated:
                    comment.author = request.user
                else:
                    comment.anonymous_name = comment_form.cleaned_data.get('anonymous_name') or 'Anonymous'
                comment.save()
                messages.success(request, 'Comment added successfully!')
                return redirect('post_detail', pk=pk)

        else:
            # Reply submit: find which comment
            for key in request.POST:
                if key.startswith('reply_') and key.endswith('-content'):
                    parent_id = key.split('_')[1].split('-')[0]
                    prefix = f'reply_{parent_id}'
                    reply_form = ReplyForm(request.POST, prefix=prefix)
                    if reply_form.is_valid():
                        parent_comment = get_object_or_404(Comment, id=parent_id)
                        reply = reply_form.save(commit=False)
                        reply.post = post
                        reply.parent = parent_comment
                        if request.user.is_authenticated:
                            reply.author = request.user
                        else:
                            reply.anonymous_name = reply_form.cleaned_data.get('anonymous_name') or 'Anonymous'
                        reply.save()
                        messages.success(request, 'Reply added!')
                        return redirect('post_detail', pk=pk)

    return render(request, 'blog/post_detail.html', {
        'post': post,
        'comments': top_level_comments,
        'comment_form': comment_form,
        'reply_forms': reply_forms,
        'categories': Category.objects.all(),
    })


# ─── Post CRUD ───────────────────────────────────────────────────────────────

class PostCreateView(LoginRequiredMixin, CreateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/post_form.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        messages.success(self.request, 'Post created successfully!')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Create Post'
        context['categories'] = Category.objects.all()
        return context


class PostUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Post
    form_class = PostForm
    template_name = 'blog/post_form.html'

    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author

    def form_valid(self, form):
        messages.success(self.request, 'Post updated successfully!')
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Edit Post'
        context['categories'] = Category.objects.all()
        return context


class PostDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Post
    template_name = 'blog/post_confirm_delete.html'
    success_url = reverse_lazy('home')

    def test_func(self):
        post = self.get_object()
        return self.request.user == post.author

    def form_valid(self, form):
        messages.success(self.request, 'Post deleted.')
        return super().form_valid(form)


# ─── Category ────────────────────────────────────────────────────────────────

class CategoryPostsView(ListView):
    model = Post
    template_name = 'blog/category_posts.html'
    context_object_name = 'posts'
    paginate_by = 6

    def get_queryset(self):
        self.category = get_object_or_404(Category, slug=self.kwargs['slug'])
        return Post.objects.filter(category=self.category).select_related('author')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        context['categories'] = Category.objects.all()
        return context


# ─── Search ──────────────────────────────────────────────────────────────────

def search_posts(request):
    query = request.GET.get('query', '')
    results = []
    if query:
        results = Post.objects.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query) |
            Q(author__username__icontains=query)
        ).select_related('author', 'category').distinct()

    return render(request, 'blog/search_results.html', {
        'results': results,
        'query': query,
        'search_form': SearchForm(initial={'query': query}),
        'categories': Category.objects.all(),
    })


# ─── User Auth & Profile ─────────────────────────────────────────────────────

def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.get_or_create(user=user)
            login(request, user)
            messages.success(request, f'Account created! Welcome, {user.username}!')
            return redirect('home')
    else:
        form = UserRegisterForm()
    return render(request, 'registration/register.html', {'form': form})


@login_required
def profile(request):
    profile_obj, _ = Profile.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile_obj)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Profile updated!')
            return redirect('profile')
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileUpdateForm(instance=profile_obj)

    user_posts = Post.objects.filter(author=request.user).order_by('-created_at')
    return render(request, 'account/profile.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'user_posts': user_posts,
        'categories': Category.objects.all(),
    })


def author_profile(request, username):
    author = get_object_or_404(User, username=username)
    author_profile_obj, _ = Profile.objects.get_or_create(user=author)
    author_posts = Post.objects.filter(author=author).order_by('-created_at')
    return render(request, 'account/author_profile.html', {
        'author': author,
        'author_profile': author_profile_obj,
        'author_posts': author_posts,
        'categories': Category.objects.all(),
    })
