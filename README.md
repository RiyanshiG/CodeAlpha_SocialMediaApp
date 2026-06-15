# SocialHub — Mini Social Media Platform (CodeAlpha Task 2)

Same easy setup as Task 1 — Django + SQLite, runs with one command.

---

## ✅ Setup — 5 commands

Open a terminal inside this folder and run:

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Create the database
python manage.py makemigrations
python manage.py migrate

# 3. Add demo users, posts, follows, likes, comments
python manage.py seed

# 4. Start the server
python manage.py runserver
```

Open **http://127.0.0.1:8000/**

---

## 🔑 Demo accounts (created by seed command)

| Username | Password   | Notes |
|----------|-----------|-------|
| admin    | admin123   | Admin / superuser |
| riya     | pass1234   | Demo user |
| arjun    | pass1234   | Demo user |
| meera    | pass1234   | Demo user |
| kabir    | pass1234   | Demo user |

Each has a bio, posts, follows, likes, and comments already set up so the
feed looks populated immediately. You can also register a brand-new account.

---

## 🧭 Features

| Feature | Where |
|---|---|
| Create posts (text + optional image) | Feed page (composer at top) |
| Like / unlike posts | Heart icon under each post |
| Comment on posts | Post detail page |
| Follow / unfollow users | Profile page, Explore page, Feed sidebar |
| User profiles with bio & avatar | `/u/<username>/` |
| Edit your profile | `/profile/edit/` |
| Explore / search users | `/explore/` |
| Notifications (likes, comments, follows) | `/notifications/` |

---

## 📁 Project structure

```
socialhub/
├── manage.py
├── requirements.txt
├── db.sqlite3              ← created automatically
├── socialhub/               ← project settings
└── social/                  ← the app
    ├── models.py            ← Profile, Post, Comment, Like, Follow, Notification
    ├── views.py              ← page logic
    ├── urls.py
    ├── forms.py
    ├── signals.py            ← auto-creates Profile when user registers
    ├── templates/social/     ← all HTML pages
    ├── static/css/           ← styling
    └── management/commands/seed.py
```

---

## 🎥 What to show in your LinkedIn demo video

1. Feed page → show posts from different users, likes, comments
2. Create a new post (with an image)
3. Like a post → notice the heart fills in
4. Open a post → add a comment
5. Go to Explore → search for a user → follow them
6. Visit your own profile → click "Edit profile" → update bio/avatar
7. Check Notifications → show likes/comments/follows appearing
8. Log out → register a brand new account → show it works end-to-end

---

## 🚀 Pushing to GitHub

```bash
git init
git add .
git commit -m "SocialHub - CodeAlpha Task 2"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/CodeAlpha_SocialMediaApp.git
git push -u origin main
```

(Replace `YOUR_USERNAME` with your GitHub username, and create the repo on
GitHub first — same process as Task 1.)

---

## ❓ Troubleshooting

**"No module named django"** → run `pip install -r requirements.txt` (or `pip3` if `pip` doesn't work).

**Port already in use** → `python manage.py runserver 8080` and open `http://127.0.0.1:8080/`.

**Want to reset all data?** Delete `db.sqlite3`, then run `python manage.py migrate` and `python manage.py seed` again.

**Images not showing for uploaded avatars/posts?** Make sure the `media/` folder exists — it's created automatically the first time you upload something.
