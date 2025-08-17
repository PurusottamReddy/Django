from django.contrib import admin
from .models import Post, Category,Contact,Comment

class ConAd(admin.ModelAdmin):
    list_display=['name',"email","mobile","subject","message"]
    search_fields=["name","mobile"]
    list_filter=["email"]
    fieldsets=(
        ('Personal Details',{"fields":("name","email","mobile")}),
        ('MSG DETAILS',{'fields':("subject","message")})
    )
# Simple registration
admin.site.register(Category)
admin.site.register(Contact,ConAd)

# Advanced registration with customization
@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['title', 'author', 'category', 'is_published', 'created_at']
    list_filter = ['is_published', 'category', 'created_at']
    search_fields = ['title', 'content']
    prepopulated_fields = {'slug': ('title',)}  # Auto-generate slug
    list_editable = ['is_published']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Post Information', {
            'fields': ('title', 'slug', 'author', 'category')
        }),
        ('Content', {
            'fields': ('content',)
        }),
        ('Publication', {
            'fields': ('is_published',),
            'classes': ('collapse',)  # Collapsible section
        })
    )

admin.site.register(Comment)    