from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Comment, Post


POSTS_PER_PAGE = 10


def paginate_posts(request, posts):
    posts = posts.select_related('author', 'category', 'location').annotate(
        comment_count=Count('comments'),
    ).order_by('-pub_date', '-pk')
    return Paginator(posts, POSTS_PER_PAGE).get_page(request.GET.get('page'))


def index(request):
    page = paginate_posts(request, Post.objects.published())
    return render(request, 'blog/index.html', {'page_obj': page})


def category_posts(request, category_slug):
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True,
    )
    page = paginate_posts(request, category.posts.published())
    return render(request, 'blog/category.html', {
        'category': category, 'page_obj': page,
    })


def profile(request, username):
    owner = get_object_or_404(get_user_model(), username=username)
    posts = owner.posts.all() if request.user == owner else owner.posts.published()
    return render(request, 'blog/profile.html', {
        'profile': owner, 'page_obj': paginate_posts(request, posts),
    })


@login_required
def edit_profile(request, username):
    if request.user.username != username:
        return redirect('blog:profile', username=username)
    form = ProfileForm(
        request.POST if request.method == 'POST' else None,
        instance=request.user,
    )
    if form.is_valid():
        owner = form.save()
        return redirect('blog:profile', username=owner.username)
    return render(request, 'blog/user.html', {'form': form})


def visible_post_or_404(request, id):
    owned = Post.objects.select_related('author', 'category', 'location').filter(
        pk=id, author_id=request.user.pk,
    ).first() if request.user.is_authenticated else None
    if owned is not None:
        return owned
    return get_object_or_404(Post.objects.published(), pk=id)


def render_post(request, post, form):
    return render(request, 'blog/detail.html', {
        'post': post,
        'form': form,
        'comments': post.comments.select_related('author'),
    })


def post_detail(request, id):
    return render_post(request, visible_post_or_404(request, id), CommentForm())


@login_required
def create_post(request):
    form = PostForm(
        request.POST if request.method == 'POST' else None, request.FILES or None,
    )
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, id):
    post = visible_post_or_404(request, id)
    if post.author_id != request.user.pk:
        return redirect('blog:post_detail', id=id)
    form = PostForm(
        request.POST if request.method == 'POST' else None,
        request.FILES or None, instance=post,
    )
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', id=id)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, id):
    post = visible_post_or_404(request, id)
    if post.author_id != request.user.pk:
        return redirect('blog:post_detail', id=id)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': PostForm(instance=post)})


@login_required
@require_POST
def add_comment(request, id):
    post = visible_post_or_404(request, id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        return redirect('blog:post_detail', id=id)
    return render_post(request, post, form)


@login_required
def edit_comment(request, id, comment_id):
    post = visible_post_or_404(request, id)
    comment = get_object_or_404(Comment, pk=comment_id, post=post)
    if comment.author_id != request.user.pk:
        return redirect('blog:post_detail', id=id)
    form = CommentForm(
        request.POST if request.method == 'POST' else None, instance=comment,
    )
    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', id=id)
    return render(request, 'blog/comment.html', {'form': form, 'comment': comment})


@login_required
def delete_comment(request, id, comment_id):
    post = visible_post_or_404(request, id)
    comment = get_object_or_404(Comment, pk=comment_id, post=post)
    if comment.author_id != request.user.pk:
        return redirect('blog:post_detail', id=id)
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', id=id)
    return render(request, 'blog/comment.html', {'comment': comment})
