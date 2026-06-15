from django import forms
from django.contrib.auth.models import User
from .models import Post, Comment, Profile


class RegisterForm(forms.Form):
    name     = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class':'form-input','placeholder':'Full name'}))
    username = forms.CharField(max_length=30, widget=forms.TextInput(attrs={'class':'form-input','placeholder':'username (no spaces)'}))
    email    = forms.EmailField(widget=forms.EmailInput(attrs={'class':'form-input','placeholder':'you@example.com'}))
    password = forms.CharField(min_length=6, widget=forms.PasswordInput(attrs={'class':'form-input','placeholder':'Min 6 characters'}))
    confirm  = forms.CharField(widget=forms.PasswordInput(attrs={'class':'form-input','placeholder':'Repeat password'}))

    def clean_username(self):
        u = self.cleaned_data['username'].strip().lower()
        if ' ' in u:
            raise forms.ValidationError("Username cannot contain spaces")
        if User.objects.filter(username=u).exists():
            raise forms.ValidationError("Username already taken")
        return u

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Email already registered")
        return email

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password') != cleaned.get('confirm'):
            raise forms.ValidationError("Passwords do not match")
        return cleaned


class LoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'class':'form-input','placeholder':'username or email'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class':'form-input','placeholder':'Password'}))


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['content', 'image']
        widgets = {
            'content': forms.Textarea(attrs={'class':'form-input','rows':3,'placeholder':"What's on your mind?"}),
            'image': forms.FileInput(attrs={'class':'form-input'}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['text']
        widgets = {
            'text': forms.TextInput(attrs={'class':'form-input','placeholder':'Write a comment…'}),
        }


class ProfileForm(forms.Form):
    name   = forms.CharField(max_length=100, widget=forms.TextInput(attrs={'class':'form-input'}))
    bio    = forms.CharField(max_length=300, required=False, widget=forms.Textarea(attrs={'class':'form-input','rows':3,'placeholder':'Tell people about yourself…'}))
    avatar = forms.ImageField(required=False, widget=forms.FileInput(attrs={'class':'form-input'}))
