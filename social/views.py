from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import login as auth_login, logout as auth_logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator

from .models import Post, Comment, Like, Follow, Notification, Profile
from .forms import RegisterForm, LoginForm, PostForm, CommentForm, ProfileForm


# ───────────────────────── Auth ─────────────────────────

def register_view(request):
    if request.user.is_authenticated:
        return redirect('feed')

    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        data = form.cleaned_data
        user = User.objects.create_user(
            username=data['username'], email=data['email'],
            password=data['password'], first_name=data['name']
        )
        auth_login(request, user)
        messages.success(request, f"Welcome to SocialHub, {user.first_name}!")
        return redirect('feed')

    return render(request, 'social/register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('feed')

    form = LoginForm(request.POST or None)
    error = None
    if request.method == 'POST' and form.is_valid():
        identifier = form.cleaned_data['username'].strip().lower()
        password = form.cleaned_data['password']

        # Allow login by username OR email
        username = identifier
        if '@' in identifier:
            user_obj = User.objects.filter(email=identifier).first()
            if user_obj:
                username = user_obj.username

        user = authenticate(request, username=username, password=password)
        if user:
            auth_login(request, user)
            return redirect('feed')
        else:
            error = "Invalid username/email or password"

    return render(request, 'social/login.html', {'form': form, 'error': error})


def logout_view(request):
    auth_logout(request)
    return redirect('feed')


# ───────────────────────── Feed & Posts ─────────────────────────

@login_required
def feed_view(request):
    form = PostForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        messages.success(request, "Post created!")
        return redirect('feed')

    posts = Post.objects.select_related('author', 'author__profile').all()
    paginator = Paginator(posts, 10)
    page_obj = paginator.get_page(request.GET.get('page', 1))

    # Suggested users to follow (not already followed, not self)
    following_ids = request.user.following.values_list('following_id', flat=True)
    suggested = User.objects.exclude(id=request.user.id).exclude(id__in=following_ids)[:5]

    comment_form = CommentForm()

    return render(request, 'social/feed.html', {
        'form': form,
        'page_obj': page_obj,
        'suggested': suggested,
        'comment_form': comment_form,
    })


@login_required
def post_detail(request, pk):
    post = get_object_or_404(Post.objects.select_related('author', 'author__profile'), pk=pk)
    comment_form = CommentForm(request.POST or None)

    if request.method == 'POST' and comment_form.is_valid():
        comment = comment_form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()

        if post.author != request.user:
            Notification.objects.create(recipient=post.author, sender=request.user, notif_type='comment', post=post)

        return redirect('post_detail', pk=pk)

    comments = post.comments.select_related('author', 'author__profile').all()
    return render(request, 'social/post_detail.html', {
        'post': post, 'comments': comments, 'comment_form': comment_form
    })


@login_required
def like_post(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like, created = Like.objects.get_or_create(post=post, user=request.user)
    if not created:
        like.delete()
    else:
        if post.author != request.user:
            Notification.objects.create(recipient=post.author, sender=request.user, notif_type='like', post=post)

    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER') or 'feed'
    return redirect(next_url)


@login_required
def add_comment(request, pk):
    post = get_object_or_404(Post, pk=pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        if post.author != request.user:
            Notification.objects.create(recipient=post.author, sender=request.user, notif_type='comment', post=post)
    next_url = request.POST.get('next') or 'feed'
    return redirect(next_url)


@login_required
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    post.delete()
    messages.success(request, "Post deleted")
    return redirect('feed')


# ───────────────────────── Profiles & Follow ─────────────────────────

def profile_view(request, username):
    user = get_object_or_404(User, username=username)
    posts = user.posts.all()

    is_following = False
    if request.user.is_authenticated and request.user != user:
        is_following = Follow.objects.filter(follower=request.user, following=user).exists()

    return render(request, 'social/profile.html', {
        'profile_user': user,
        'posts': posts,
        'is_following': is_following,
    })


@login_required
def edit_profile(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES)
        if form.is_valid():
            data = form.cleaned_data
            request.user.first_name = data['name']
            request.user.save()
            profile.bio = data['bio']
            if data['avatar']:
                profile.avatar = data['avatar']
            profile.save()
            messages.success(request, "Profile updated")
            return redirect('profile', username=request.user.username)
    else:
        form = ProfileForm(initial={'name': request.user.first_name, 'bio': profile.bio})

    return render(request, 'social/edit_profile.html', {'form': form})


@login_required
def follow_toggle(request, username):
    target = get_object_or_404(User, username=username)
    if target == request.user:
        return redirect('profile', username=username)

    follow, created = Follow.objects.get_or_create(follower=request.user, following=target)
    if not created:
        follow.delete()
    else:
        Notification.objects.create(recipient=target, sender=request.user, notif_type='follow')

    return redirect('profile', username=username)


# ───────────────────────── Explore / Search ─────────────────────────

@login_required
def explore_view(request):
    query = request.GET.get('search', '').strip()
    users = User.objects.exclude(id=request.user.id)
    if query:
        users = users.filter(Q(username__icontains=query) | Q(first_name__icontains=query))
    users = users.select_related('profile')[:30]

    following_ids = set(request.user.following.values_list('following_id', flat=True))

    return render(request, 'social/explore.html', {
        'users': users, 'search': query, 'following_ids': following_ids
    })


# ───────────────────────── Notifications ─────────────────────────

@login_required
def notifications_view(request):
    notifs = request.user.notifications.select_related('sender', 'sender__profile', 'post').all()
    notifs.filter(is_read=False).update(is_read=True)
    return render(request, 'social/notifications.html', {'notifications': notifs})
