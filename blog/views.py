from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from .models import Post
from .forms import PostForm


def post_list(request):
    """Display list of published posts with search and ordering"""
    # Get only published posts
    posts = Post.objects.filter(published_date__isnull=False)

    # Search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        posts = posts.filter(
            Q(title__icontains=search_query) | Q(text__icontains=search_query)
        )

    # Ordering functionality
    order_by = request.GET.get('order', '-published_date')
    valid_orders = {
        'title': 'title',
        '-title': '-title',
        'created_date': 'created_date',
        '-created_date': '-created_date',
        'published_date': 'published_date',
        '-published_date': '-published_date',
    }

    if order_by in valid_orders:
        posts = posts.order_by(valid_orders[order_by])
    else:
        posts = posts.order_by('-published_date')  # Default

    context = {
        'posts': posts,
        'search_query': search_query,
        'current_order': order_by,
    }
    return render(request, 'blog/post_list.html', context)


def post_detail(request, pk):
    """Display single post detail"""
    post = get_object_or_404(Post, pk=pk)

    # Only show published posts (unless user is author)
    if not post.is_published() and (not request.user.is_authenticated or request.user != post.author):
        return redirect('blog:post_list')

    context = {'post': post}
    return render(request, 'blog/post_detail.html', context)


@login_required
def post_create(request):
    """Create new post (requires login)"""
    if request.method == 'POST':
        form = PostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user  # Set author to current user
            post.save()
            return redirect('blog:post_detail', pk=post.pk)
    else:
        form = PostForm()

    context = {'form': form, 'action': 'Create'}
    return render(request, 'blog/post_form.html', context)


@login_required
def post_edit(request, pk):
    """Edit existing post (requires login and ownership)"""
    post = get_object_or_404(Post, pk=pk)

    # Check if user is the author
    if request.user != post.author:
        return redirect('blog:post_detail', pk=post.pk)

    if request.method == 'POST':
        form = PostForm(request.POST, instance=post)
        if form.is_valid():
            form.save()
            return redirect('blog:post_detail', pk=post.pk)
    else:
        form = PostForm(instance=post)

    context = {'form': form, 'post': post, 'action': 'Edit'}
    return render(request, 'blog/post_form.html', context)
