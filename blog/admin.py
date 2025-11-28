from django.contrib import admin
from django.utils import timezone
from django.utils.html import format_html
from .models import Post


@admin.action(description='Publish selected posts')
def publish_posts(modeladmin, request, queryset):
    """Admin action to publish multiple posts"""
    queryset.update(published_date=timezone.now())


@admin.action(description='Unpublish selected posts')
def unpublish_posts(modeladmin, request, queryset):
    """Admin action to unpublish multiple posts"""
    queryset.update(published_date=None)


class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'created_date', 'publication_status', 'published_date')
    list_filter = ('author', 'created_date', 'published_date')
    search_fields = ('title', 'text')
    date_hierarchy = 'created_date'
    actions = [publish_posts, unpublish_posts]

    fieldsets = (
        ('Post Content', {
            'fields': ('title', 'text', 'author')
        }),
        ('Publishing', {
            'fields': ('published_date',),
            'description': 'Leave blank to keep post unpublished. Click "Publish Now" button below to publish immediately.'
        }),
    )

    readonly_fields = ('created_date',)

    def publication_status(self, obj):
        """Display publication status with color"""
        if obj.published_date:
            return format_html(
                '<span style="color: green; font-weight: bold;">✓ Published</span>'
            )
        return format_html(
            '<span style="color: orange; font-weight: bold;">○ Draft</span>'
        )
    publication_status.short_description = 'Status'

    def save_model(self, request, obj, form, change):
        """Auto-set author to current user if creating new post"""
        if not change:  # Creating new post
            obj.author = request.user
        super().save_model(request, obj, form, change)

    def response_change(self, request, obj):
        """Handle publish now button"""
        if "_publish" in request.POST:
            obj.publish()
            self.message_user(request, f'Post "{obj.title}" has been published.')
            return self.response_post_save_change(request, obj)
        return super().response_change(request, obj)

    # Add custom admin button (requires template override)
    change_form_template = 'admin/blog/post/change_form.html'


admin.site.register(Post, PostAdmin)
