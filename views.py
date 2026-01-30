from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Post, Comment

@login_required
def feed(request):
    if request.method == 'POST':
        content = request.POST.get('content')
        image = request.FILES.get('post_image') # Prepared for photos
        if content or image:
            Post.objects.create(user=request.user, content=content, image=image)
            return redirect('feed')
            
    posts = Post.objects.all().order_by('-created_at')
    all_users = User.objects.exclude(id=request.user.id)
    return render(request, 'social/feed.html', {'posts': posts, 'all_users': all_users})

# FIXED: Added to stop login_view AttributeError
def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('feed')
    else:
        form = AuthenticationForm()
    return render(request, 'social/login.html', {'form': form})

# FIXED: Added to stop register AttributeError
def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('feed')
    else:
        form = UserCreationForm()
    return render(request, 'social/register.html', {'form': form})

# FIXED: Added to stop logout_view AttributeError
def logout_view(request):
    logout(request)
    return redirect('login')

# FIXED: Added to stop profile AttributeError
@login_required
def profile(request, username):
    user_to_show = get_object_or_404(User, username=username)
    user_posts = Post.objects.filter(user=user_to_show).order_by('-created_at')
    return render(request, 'social/profile.html', {
        'profile_user': user_to_show, 
        'posts': user_posts
    })

# FIXED: Added to stop follow_user AttributeError
@login_required
def follow_user(request, username):
    user_to_follow = get_object_or_404(User, username=username)
    if user_to_follow != request.user:
        # Assuming your Profile model has a 'following' ManyToManyField
        my_profile = request.user.profile
        if user_to_follow.profile in my_profile.following.all():
            my_profile.following.remove(user_to_follow.profile)
        else:
            my_profile.following.add(user_to_follow.profile)
    return redirect('profile', username=username)

@login_required
def like_post(request, post_id):
    post = get_object_or_404(Post, id=post_id)
    if request.user in post.likes.all():
        post.likes.remove(request.user)
    else:
        post.likes.add(request.user)
    return redirect('feed')

@login_required
def add_comment(request, post_id):
    if request.method == 'POST':
        content = request.POST.get('comment_content')
        if content:
            post = get_object_or_404(Post, id=post_id)
            Comment.objects.create(post=post, user=request.user, content=content)
    return redirect('feed')