from django.contrib import admin
from django import forms
from .models import *

# Register your models here.

class SIGSLeadershipInline(admin.StackedInline):
    model = SIGSLeadership
    extra = 1

class SIGSForm(forms.ModelForm):
    class Meta:
        model = SIGS
        fields = '__all__'
        widgets = {
            'primary_color': forms.TextInput(attrs={'type': 'color', 'class': 'color-picker'}),
        }

@admin.register(SIGS)
class SIGSAdmin(admin.ModelAdmin):
    form = SIGSForm
    inlines = [SIGSLeadershipInline]
    prepopulated_fields = { "slug": ["name"] }
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'slug', 'expanded_name', 'about', 'logo')
        }),
        ('Website & Links', {
            'fields': ('website', 'link_name')
        }),
        ('Social Media', {
            'fields': ('discord_link', 'instagram_link', 'github_link', 'linkedin_link'),
            'description': 'Optional social media links for this SIG. Leave blank if not applicable.'
        }),
        ('Meeting Information', {
            'fields': ('meeting_days', 'meeting_start_time', 'meeting_end_time', 'meeting_location'),
            'description': 'Optional meeting information for this SIG. Leave blank if not applicable.'
        }),
        ('Branding', {
            'fields': ('primary_color',),
            'description': 'Choose a primary color for this SIG. This will be used for theming the SIG page.'
        }),
    )

@admin.register(CarouselImage)
class CarouselImageAdmin(admin.ModelAdmin):
    pass

class EventImageInline(admin.TabularInline):
    model = EventImage
    extra = 1
    fields = ('image', 'sort_order')
    verbose_name = "Additional image"
    verbose_name_plural = "Additional images (shown below the main flyer, ordered by sort order)"

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    inlines = [EventImageInline]
    prepopulated_fields = {"slug": ["title"]}
    list_display = ('title', 'event_date', 'sig', 'kind', 'location')
    list_filter = ('sig', 'kind')
    search_fields = ('title', 'description', 'location')
    fieldsets = (
        ('Event Details', {
            'fields': ('title', 'slug', 'image', 'description')
        }),
        ('Schedule', {
            'fields': ('event_date', 'location')
        }),
        ('Links', {
            'fields': ('rsvp_link',),
            'description': 'Optional RSVP link. Shows an RSVP button on the event page when set.'
        }),
        ('Classification', {
            'fields': ('sig', 'kind'),
            'description': 'Optionally link to a SIG and categorize the event type.'
        }),
    )

@admin.register(Sponsor)
class SponsorAdmin(admin.ModelAdmin):
    readonly_fields = ['created_at']

@admin.register(ACMKekuhaupioCohort)
class ACMKekuhaupioCohort(admin.ModelAdmin):
    readonly_fields = ['created_at']

@admin.register(Leadership)
class LeadershipAdmin(admin.ModelAdmin):
    pass

@admin.register(FAQ)
class FAQ(admin.ModelAdmin):
    pass