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

class EventHostInline(admin.TabularInline):
    model = EventHost
    extra = 1
    fields = ('name', 'url', 'sort_order')
    verbose_name = "Outside host"
    verbose_name_plural = "Outside hosts (outside host or sponsor for this event; leave empty when ACM or a SIG is the only host)"

class EventImageInline(admin.TabularInline):
    model = EventImage
    extra = 1
    fields = ('image', 'sort_order')
    verbose_name = "Additional image"
    verbose_name_plural = "Additional images (shown below the main flyer, ordered by sort order)"

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    inlines = [EventHostInline, EventImageInline]
    prepopulated_fields = {"slug": ["title"]}
    list_display = ('title', 'event_date', 'sig_names', 'kind', 'location')
    list_filter = ('sigs', 'kind')
    search_fields = ('title', 'description', 'location')
    filter_horizontal = ('sigs',)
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
            'fields': ('sigs', 'show_acm_as_host', 'kind'),
            'description': 'Optionally link one or more existing SIGs and categorize the event type. New SIGs are created from SIG admin.'
        }),
    )

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        formfield = super().formfield_for_dbfield(db_field, request, **kwargs)
        if db_field.name == 'sigs':
            # Only pick existing SIGs here; new SIGs are created from SIG admin
            formfield.widget.can_add_related = False
            formfield.widget.can_change_related = False
            formfield.widget.can_delete_related = False
            formfield.widget.can_view_related = False
        return formfield

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('sigs')

    @admin.display(description='SIGs')
    def sig_names(self, obj):
        return ', '.join(sig.name for sig in obj.sigs.all()) or 'ACM'

@admin.register(Sponsor)
class SponsorAdmin(admin.ModelAdmin):
    readonly_fields = ['created_at']

@admin.register(ACMKekuhaupioCohort)
class ACMKekuhaupioCohortAdmin(admin.ModelAdmin):
    # Archived: the public cohorts page was retired (#66). Past records stay viewable, but nothing new can be entered.
    list_display = ('name', 'semester', 'created_at')
    list_filter = ('semester',)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

@admin.register(Leadership)
class LeadershipAdmin(admin.ModelAdmin):
    pass

@admin.register(FAQ)
class FAQ(admin.ModelAdmin):
    pass