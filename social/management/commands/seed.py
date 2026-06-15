import random
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from social.models import Profile, Post, Comment, Like, Follow, Notification


DEMO_USERS = [
    {'username': 'admin',  'name': 'Admin',  'email': 'admin@socialhub.com', 'bio': 'Building SocialHub 🚀', 'admin': True},
    {'username': 'riya',   'name': 'Riya Sharma', 'email': 'riya@example.com',  'bio': 'Photographer | Coffee lover ☕'},
    {'username': 'arjun',  'name': 'Arjun Patel', 'email': 'arjun@example.com', 'bio': 'Software engineer. Building cool stuff.'},
    {'username': 'meera',  'name': 'Meera Nair',  'email': 'meera@example.com', 'bio': 'Travel blogger ✈️ exploring India one city at a time'},
    {'username': 'kabir',  'name': 'Kabir Singh', 'email': 'kabir@example.com', 'bio': 'Fitness enthusiast 💪'},
]

SAMPLE_POSTS = [
    "Just had the most amazing cup of filter coffee ☕ Mornings like this make everything better!",
    "Working on a new project today. Excited to share more soon 🚀",
    "Sunset views from my balcony tonight 🌅 Nature never disappoints.",
    "Finished a 5km run this morning! Feeling great 💪",
    "Anyone else binge-watching shows this weekend? Recommendations welcome!",
    "Excited to start this internship journey with CodeAlpha 🎉",
    "Just deployed my first full stack app! Small wins matter.",
    "Weekend trip to the mountains was exactly what I needed.",
    "Learning Django has been such a fun experience so far.",
    "Coffee + Code = perfect Sunday combo ☕💻",
]


class Command(BaseCommand):
    help = 'Seeds the database with demo users, posts, follows, likes, comments'

    def handle(self, *args, **kwargs):
        # Clear existing data
        Notification.objects.all().delete()
        Like.objects.all().delete()
        Comment.objects.all().delete()
        Post.objects.all().delete()
        Follow.objects.all().delete()
        User.objects.filter(username__in=[u['username'] for u in DEMO_USERS]).delete()

        users = []
        for u in DEMO_USERS:
            if u.get('admin'):
                user = User.objects.create_superuser(
                    username=u['username'], email=u['email'],
                    password='admin123', first_name=u['name']
                )
            else:
                user = User.objects.create_user(
                    username=u['username'], email=u['email'],
                    password='pass1234', first_name=u['name']
                )
            Profile.objects.filter(user=user).update(bio=u['bio'])
            users.append(user)

        self.stdout.write(self.style.SUCCESS(f'✅ {len(users)} demo users created'))

        # Create posts
        posts = []
        for i, text in enumerate(SAMPLE_POSTS):
            author = users[i % len(users)]
            post = Post.objects.create(author=author, content=text)
            posts.append(post)

        self.stdout.write(self.style.SUCCESS(f'✅ {len(posts)} posts created'))

        # Random follows (everyone follows admin, plus some cross-follows)
        admin = users[0]
        for u in users[1:]:
            Follow.objects.get_or_create(follower=u, following=admin)
        for i in range(len(users)):
            for j in range(len(users)):
                if i != j and random.random() < 0.4:
                    Follow.objects.get_or_create(follower=users[i], following=users[j])

        # Random likes
        for post in posts:
            likers = random.sample(users, k=random.randint(1, len(users)))
            for liker in likers:
                Like.objects.get_or_create(post=post, user=liker)

        # Random comments
        comment_texts = ["Nice!", "Love this 😍", "So true!", "Great post!", "Totally agree.", "Amazing 🔥"]
        for post in posts:
            for _ in range(random.randint(0, 3)):
                commenter = random.choice(users)
                Comment.objects.create(post=post, author=commenter, text=random.choice(comment_texts))

        self.stdout.write(self.style.SUCCESS('✅ Follows, likes, and comments seeded'))
        self.stdout.write(self.style.SUCCESS(''))
        self.stdout.write(self.style.SUCCESS('Login with any of these:'))
        for u in DEMO_USERS:
            pw = 'admin123' if u.get('admin') else 'pass1234'
            self.stdout.write(f"  {u['username']} / {pw}")
        self.stdout.write(self.style.SUCCESS(''))
        self.stdout.write(self.style.SUCCESS('Run "python manage.py runserver" to start.'))
