from django import forms
from .models import Post, Category
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ['title', 'slug', 'content', 'category', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter post title'
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 16,
                'placeholder': 'Write your post content here...'
            }),
            'category': forms.Select(attrs={'class': 'form-control'}),
        }
    
    def clean_title(self):
        title = self.cleaned_data['title']
        if len(title) < 5:
            raise forms.ValidationError("Title must be at least 5 characters long.")
        return title

class ContactForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Your Name'
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'your@email.com'
        })
    )
    subject = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Subject'
        })
    )
    message = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 5,
            'placeholder': 'Your message here...'
        })
    )
    mobile = forms.IntegerField(
         widget=forms.NumberInput(attrs={
        'class': 'form-control',
        'placeholder': 'Enter your number here'
    })
    )

    def clean_mobile(self):
        mob=str(self.cleaned_data["mobile"])
        if not len(mob)==10:
            raise forms.ValidationError("mobile no must contain only 10 num")
        return self.cleaned_data['mobile']
    
    def cln_email(self):
        email = self.cleaned_data['email']
        if not email.endswith('.com'):
            raise forms.ValidationError("Email must end with .com")
        return email
    

class CustomSignUp(UserCreationForm):
    email=forms.EmailField(required=True,help_text="enter email") 
    ROLE_CHOICES=[
        ('user','User'),
        ('author','Author'),
    ]

    role=forms.ChoiceField(choices=ROLE_CHOICES,widget=forms.RadioSelect)
    
    class Meta:
        model=User
        fields=('username','email','password1',"password2","role")


    def cleann_email(self):
        email=self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("email is already registred")
        return email  