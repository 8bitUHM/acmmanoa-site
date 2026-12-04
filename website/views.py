from django.templatetags.static import static
from django.shortcuts import render, get_object_or_404
from django.http import Http404, HttpResponse
from .models import *

def health(request):
    return HttpResponse("healthy\n", content_type="text/plain")

def home(request):
    # sigs = SIGS.objects.select_related('image').all()
    sigs = SIGS.objects.all()
    carousel_images = CarouselImage.objects.all().order_by('-created_at')
    questions = FAQ.objects.all().order_by('created_at')
    # Get the 3 most recent upcoming events
    from django.utils import timezone
    upcoming_events = Event.objects.filter(event_date__gte=timezone.now().date()).order_by('event_date')[:3]
    return render(request, 'pages/home.html', {
        "programs": sigs, 
        "carousel_images": carousel_images, 
        "questions": questions,
        "upcoming_events": upcoming_events
    })

def about(request):
    leaders = Leadership.objects.all().order_by('title')
    try:
        president = Leadership.objects.get(title='1')  # '1' is President in TITLE_CHOICES
        president_name = president.name
    except Leadership.DoesNotExist:
        president_name = None
    return render(request, 'pages/about.html', {"leaders": leaders, "president_name": president_name})

def events(request):
    from django.utils import timezone as dj_timezone

    all_events = Event.objects.prefetch_related('sigs').order_by('event_date')
    sigs = SIGS.objects.all()

    events_data = []
    for ev in all_events:
        # Format in local TIME_ZONE (Pacific/Honolulu) so calendar days match admin
        local_dt = dj_timezone.localtime(ev.event_date)
        events_data.append({
            'title': ev.title,
            'slug': ev.slug,
            'date': local_dt.strftime('%Y-%m-%d'),
            'time': local_dt.strftime('%H:%M'),
            'location': ev.location or '',
            'kind': ev.kind,
            'sigs': [s.slug for s in ev.sigs.all()],
        })

    sigs_data = []
    for sig in sigs:
        sigs_data.append({
            'slug': sig.slug,
            'name': sig.name,
            'color': sig.primary_color,
            'light': sig.get_light_color(),
            'dark': sig.get_secondary_color(),
            'meeting_day': sig.meeting_days or '',
        })

    return render(request, 'pages/events.html', {
        'sigs': sigs,
        'events_data': events_data,
        'sigs_data': sigs_data,
    })

def event_detail(request, slug):
    event = get_object_or_404(Event, slug=slug)
    event_sigs = list(event.sigs.order_by('name'))
    event_hosts = list(event.hosts.order_by('sort_order', 'id'))
    # ACM is listed when officers ask for it, or when nobody else is hosting
    show_acm = event.show_acm_as_host or not (event_sigs or event_hosts)

    if event.image:
        og_image_url = request.build_absolute_uri(
            event.image.url.replace('/download/', '/get/', 1)
        )
    else:
        og_image_url = request.build_absolute_uri(
            static('website/acm_logo.png')
        )

    extra_images = list(event.images.order_by('sort_order', 'id'))

    return render(request, 'pages/event_detail.html', {
        "event": event,
        "event_sigs": event_sigs,
        "event_hosts": event_hosts,
        "show_acm": show_acm,
        "extra_images": extra_images,
        "og_image_url": og_image_url,
    })

def sponsors(request):
    sponsors = Sponsor.objects.defer('created_at').all()
    return render(request, 'pages/sponsors.html', {"sponsors": sponsors})

def icspace(request):
    return render(request, 'pages/icspace.html')

def sigs_index(request):
    sigs = SIGS.objects.all()
    return render(request, 'pages/sigs.html', {"sigs": sigs})

def sig_detail(request, slug):
    sig = get_object_or_404(SIGS, slug=slug)
    if sig.logo:
        og_image_url = request.build_absolute_uri(
            sig.logo.url.replace('/download/', '/get/', 1)
        )
    else:
        og_image_url = request.build_absolute_uri(
            static('website/acm_logo.png')
    )
    leadership = SIGSLeadership.objects.filter(sigs=sig).order_by('id')
    sig_colors = {
        'primary': sig.primary_color,
        'secondary': sig.get_secondary_color(),
        'light': sig.get_light_color()
    }
    return render(request, 'pages/sigs.html', {
        "sig": sig, 
        "leadership": leadership,
        "og_image_url": og_image_url,
        "sig_colors": sig_colors
    })

# def cohorts(request):
#     cohorts = ACMKekuhaupioCohort.objects.defer('created_at').all().order_by('-image', '-comments')
#     semesters = ACMKekuhaupioCohort.objects.all().values_list('semester', flat=True).distinct()
#     return render(request, 'pages/cohorts.html', {"cohorts": cohorts, "semesters": semesters})

def cohorts(request):
    raise Http404("Page not found")

# def impact(request):
#     return render(request, 'pages/impact.html')

def impact(request):
    raise Http404("Page not found")
