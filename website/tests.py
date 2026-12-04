from django.test import TestCase, TransactionTestCase
from django.contrib.auth.models import User
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.urls import NoReverseMatch, reverse
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from django.core.files import File as DjangoFile
from .models import (
    File,
    Sponsor,
    SIGS,
    SIGSLeadership,
    CarouselImage,
    Event,
    EventHost,
    EventImage,
    ACMKekuhaupioCohort,
    Leadership,
    FAQ
)
from datetime import datetime, timedelta
import os

class FileModelTest(TestCase):
    def setUp(self):
        self.file = File.objects.create(
            bytes="test_bytes",
            filename="test.txt",
            mimetype="text/plain"
        )

    def test_file_creation(self):
        self.assertEqual(self.file.bytes, "test_bytes")
        self.assertEqual(self.file.filename, "test.txt")
        self.assertEqual(self.file.mimetype, "text/plain")
        self.assertEqual(str(self.file), "test.txt")

    def test_file_update(self):
        self.file.filename = "updated.txt"
        self.file.bytes = "updated_bytes"
        self.file.save()
        
        updated_file = File.objects.get(id=self.file.id)
        self.assertEqual(updated_file.filename, "updated.txt")
        self.assertEqual(updated_file.bytes, "updated_bytes")

    def test_file_deletion(self):
        file_id = self.file.id
        self.file.delete()
        with self.assertRaises(File.DoesNotExist):
            File.objects.get(id=file_id)

class SponsorModelTest(TestCase):
    def setUp(self):
        # Create a test image file
        self.image_content = SimpleUploadedFile(
            "test_sponsor.webp",
            b"file_content",
            content_type="image/webp"
        )
        self.sponsor = Sponsor.objects.create(
            name="Test Sponsor",
            website="https://example.com",
            image=self.image_content
        )

    def test_sponsor_creation(self):
        self.assertEqual(self.sponsor.name, "Test Sponsor")
        self.assertEqual(self.sponsor.website, "https://example.com")
        self.assertTrue(isinstance(self.sponsor.created_at, datetime))
        self.assertEqual(str(self.sponsor), "Test Sponsor")
        self.assertTrue(self.sponsor.image.name.endswith('test_sponsor.webp'))

    def test_sponsor_update(self):
        self.sponsor.name = "Updated Sponsor"
        self.sponsor.website = "https://updated.com"
        self.sponsor.save()
        
        updated_sponsor = Sponsor.objects.get(id=self.sponsor.id)
        self.assertEqual(updated_sponsor.name, "Updated Sponsor")
        self.assertEqual(updated_sponsor.website, "https://updated.com")

    def test_sponsor_without_optional_fields(self):
        sponsor_minimal = Sponsor.objects.create(
            name="Minimal Sponsor"
        )
        self.assertEqual(sponsor_minimal.name, "Minimal Sponsor")
        self.assertEqual(sponsor_minimal.website, "")
        self.assertEqual(sponsor_minimal.details, "")
        self.assertFalse(sponsor_minimal.image.name)  # Check if image field is empty

    def test_sponsor_deletion(self):
        image_path = self.sponsor.image.name
        sponsor_id = self.sponsor.id
        self.sponsor.delete()
        
        # Check sponsor is deleted
        with self.assertRaises(Sponsor.DoesNotExist):
            Sponsor.objects.get(id=sponsor_id)
        
        # Check associated file is deleted
        self.assertEqual(File.objects.filter(filename=image_path).count(), 0)

    def test_sponsor_unique_name(self):
        with self.assertRaises(Exception):
            Sponsor.objects.create(
                name="Test Sponsor"  # Same name as existing
            )

    def test_sponsor_details_max_length(self):
        long_details = "x" * 251  # Exceeds 250 character limit
        sponsor = Sponsor(
            name="Long Details Sponsor",
            details=long_details
        )
        with self.assertRaises(Exception):
            sponsor.full_clean()  # This will trigger validation

class SIGSModelTest(TestCase):
    def setUp(self):
        self.image_content = SimpleUploadedFile(
            "test_sigs.webp",
            b"file_content",
            content_type="image/webp"
        )
        self.sigs = SIGS.objects.create(
            name="Test SIG",
            website="https://example.com",
            link_name="Visit Test",
            logo=self.image_content
        )

    def test_sigs_creation(self):
        self.assertEqual(self.sigs.name, "Test SIG")
        self.assertEqual(self.sigs.website, "https://example.com")
        self.assertEqual(self.sigs.link_name, "Visit Test")
        self.assertEqual(str(self.sigs), "Test SIG")
        self.assertTrue(self.sigs.logo.name.endswith('test_sigs.webp'))

    def test_sigs_update(self):
        self.sigs.name = "Updated SIG"
        self.sigs.link_name = "Updated Link"
        self.sigs.save()
        
        updated_sigs = SIGS.objects.get(id=self.sigs.id)
        self.assertEqual(updated_sigs.name, "Updated SIG")
        self.assertEqual(updated_sigs.link_name, "Updated Link")

    def test_sigs_deletion(self):
        logo_path = self.sigs.logo.name
        sigs_id = self.sigs.id
        self.sigs.delete()
        
        with self.assertRaises(SIGS.DoesNotExist):
            SIGS.objects.get(id=sigs_id)
        self.assertEqual(File.objects.filter(filename=logo_path).count(), 0)

    def test_sigs_unique_constraints(self):
        # Test unique name constraint
        with self.assertRaises(Exception):
            SIGS.objects.create(
                name="Test SIG",  # Same name as existing
                slug="different-slug"
            )
        
        # Test unique slug constraint
        with self.assertRaises(Exception):
            SIGS.objects.create(
                name="Different Name",
                slug="test-sig"  # Same slug as existing
            )

class SIGSLeadershipModelTest(TestCase):
    def setUp(self):
        self.sigs = SIGS.objects.create(
            name="Test SIG",
            slug="test-sig"
        )
        self.image_content = SimpleUploadedFile(
            "test_leader.webp",
            b"file_content",
            content_type="image/webp"
        )
        self.leader = SIGSLeadership.objects.create(
            sigs=self.sigs,
            name="Test Leader",
            role="President",
            profile=self.image_content
        )

    def test_sigs_leadership_creation(self):
        self.assertEqual(self.leader.sigs, self.sigs)
        self.assertEqual(self.leader.name, "Test Leader")
        self.assertEqual(self.leader.role, "President")
        self.assertEqual(str(self.leader), "Test Leader")
        self.assertTrue(self.leader.profile.name.endswith('test_leader.webp'))

    def test_sigs_leadership_without_image(self):
        leader_no_image = SIGSLeadership.objects.create(
            sigs=self.sigs,
            name="Leader No Image",
            role="Vice President"
        )
        self.assertEqual(leader_no_image.name, "Leader No Image")
        self.assertEqual(leader_no_image.role, "Vice President")
        self.assertFalse(leader_no_image.profile.name)  # Check if profile field is empty

    def test_sigs_leadership_update(self):
        self.leader.name = "Updated Leader"
        self.leader.role = "Vice President"
        self.leader.save()
        
        updated_leader = SIGSLeadership.objects.get(id=self.leader.id)
        self.assertEqual(updated_leader.name, "Updated Leader")
        self.assertEqual(updated_leader.role, "Vice President")

    def test_sigs_leadership_deletion(self):
        profile_path = self.leader.profile.name
        leader_id = self.leader.id
        self.leader.delete()
        
        with self.assertRaises(SIGSLeadership.DoesNotExist):
            SIGSLeadership.objects.get(id=leader_id)
        self.assertEqual(File.objects.filter(filename=profile_path).count(), 0)

    def test_sigs_leadership_cascade_delete(self):
        # Test that leadership is deleted when SIGS is deleted
        leader_id = self.leader.id
        self.sigs.delete()
        
        with self.assertRaises(SIGSLeadership.DoesNotExist):
            SIGSLeadership.objects.get(id=leader_id)

    def test_sigs_leadership_relationship(self):
        # Test multiple leaders for same SIG
        leader2 = SIGSLeadership.objects.create(
            sigs=self.sigs,
            name="Second Leader",
            role="Secretary"
        )
        
        self.assertEqual(self.sigs.sigsleadership_set.count(), 2)
        self.assertIn(self.leader, self.sigs.sigsleadership_set.all())
        self.assertIn(leader2, self.sigs.sigsleadership_set.all())

class CarouselImageModelTest(TestCase):
    def setUp(self):
        self.image_content = SimpleUploadedFile(
            "test_carousel.webp",
            b"file_content",
            content_type="image/webp"
        )
        self.carousel = CarouselImage.objects.create(
            caption="Test Caption",
            image=self.image_content
        )

    def test_carousel_creation(self):
        self.assertEqual(self.carousel.caption, "Test Caption")
        self.assertTrue(isinstance(self.carousel.created_at, datetime))
        self.assertEqual(str(self.carousel), "Test Caption")
        self.assertTrue(self.carousel.image.name.endswith('test_carousel.webp'))

    def test_carousel_update(self):
        self.carousel.caption = "Updated Caption"
        self.carousel.save()
        
        updated_carousel = CarouselImage.objects.get(id=self.carousel.id)
        self.assertEqual(updated_carousel.caption, "Updated Caption")

    def test_carousel_deletion(self):
        image_path = self.carousel.image.name
        carousel_id = self.carousel.id
        self.carousel.delete()
        
        with self.assertRaises(CarouselImage.DoesNotExist):
            CarouselImage.objects.get(id=carousel_id)
        self.assertEqual(File.objects.filter(filename=image_path).count(), 0)

    def test_carousel_no_caption(self):
        carousel_no_caption = CarouselImage.objects.create()
        self.assertEqual(str(carousel_no_caption), f"Image {carousel_no_caption.id}")

class EventModelTest(TestCase):
    def setUp(self):
        self.event_date = timezone.now() + timedelta(days=1)
        self.image_content = SimpleUploadedFile(
            "test_event.webp",
            b"file_content",
            content_type="image/webp"
        )
        self.event = Event.objects.create(
            title="Test Event",
            description="Test Description",
            event_date=self.event_date,
            image=self.image_content
        )

    def test_event_creation(self):
        self.assertEqual(self.event.title, "Test Event")
        self.assertEqual(self.event.description, "Test Description")
        self.assertEqual(self.event.event_date, self.event_date)
        self.assertTrue(isinstance(self.event.created_at, datetime))
        self.assertEqual(str(self.event), "Test Event")
        self.assertTrue(self.event.image.name.endswith('test_event.webp'))

    def test_event_update(self):
        new_date = timezone.now() + timedelta(days=2)
        self.event.title = "Updated Event"
        self.event.event_date = new_date
        self.event.save()
        
        updated_event = Event.objects.get(id=self.event.id)
        self.assertEqual(updated_event.title, "Updated Event")
        self.assertEqual(updated_event.event_date, new_date)

    def test_event_deletion(self):
        image_path = self.event.image.name
        event_id = self.event.id
        self.event.delete()
        
        with self.assertRaises(Event.DoesNotExist):
            Event.objects.get(id=event_id)
        self.assertEqual(File.objects.filter(filename=image_path).count(), 0)

    def test_event_without_optional_fields(self):
        event_minimal = Event.objects.create(
            title="Minimal Event",
            slug="minimal-event",
            description="Minimal description",
            event_date=timezone.now() + timedelta(days=1)
        )
        self.assertEqual(event_minimal.title, "Minimal Event")
        self.assertEqual(event_minimal.slug, "minimal-event")
        self.assertEqual(event_minimal.location, "")
        self.assertFalse(event_minimal.image.name)  # Check if image field is empty

    def test_event_unique_constraints(self):
        # Test unique title constraint
        with self.assertRaises(Exception):
            Event.objects.create(
                title="Test Event",  # Same title as existing
                slug="different-slug",
                description="Different description",
                event_date=timezone.now() + timedelta(days=3)
            )
        
        # Test unique slug constraint
        with self.assertRaises(Exception):
            Event.objects.create(
                title="Different Title",
                slug="test-event",  # Same slug as existing
                description="Different description",
                event_date=timezone.now() + timedelta(days=3)
            )

class ACMKekuhaupioCohortModelTest(TestCase):
    def setUp(self):
        self.image_content = SimpleUploadedFile(
            "test_cohort.webp",
            b"file_content",
            content_type="image/webp"
        )
        self.cohort = ACMKekuhaupioCohort.objects.create(
            name="Test Student",
            semester="Fall 2024",
            accomplishments="Test Accomplishments",
            comments="Test Comments",
            image=self.image_content
        )

    def test_cohort_creation(self):
        self.assertEqual(self.cohort.name, "Test Student")
        self.assertEqual(self.cohort.semester, "Fall 2024")
        self.assertEqual(self.cohort.accomplishments, "Test Accomplishments")
        self.assertEqual(self.cohort.comments, "Test Comments")
        self.assertTrue(isinstance(self.cohort.created_at, datetime))
        self.assertEqual(str(self.cohort), "Test Student")
        self.assertTrue(self.cohort.image.name.endswith('test_cohort.webp'))

    def test_cohort_update(self):
        self.cohort.name = "Updated Student"
        self.cohort.semester = "Spring 2025"
        self.cohort.save()
        
        updated_cohort = ACMKekuhaupioCohort.objects.get(id=self.cohort.id)
        self.assertEqual(updated_cohort.name, "Updated Student")
        self.assertEqual(updated_cohort.semester, "Spring 2025")

    def test_cohort_deletion(self):
        image_path = self.cohort.image.name
        cohort_id = self.cohort.id
        self.cohort.delete()
        
        with self.assertRaises(ACMKekuhaupioCohort.DoesNotExist):
            ACMKekuhaupioCohort.objects.get(id=cohort_id)
        self.assertEqual(File.objects.filter(filename=image_path).count(), 0)

class LeadershipModelTest(TestCase):
    def setUp(self):
        self.image_content = SimpleUploadedFile(
            "test_leader.webp",
            b"file_content",
            content_type="image/webp"
        )
        self.leader = Leadership.objects.create(
            name="Test Leader",
            title="1",  # President
            bio="Test Bio",
            image=self.image_content
        )

    def test_leadership_creation(self):
        self.assertEqual(self.leader.name, "Test Leader")
        self.assertEqual(self.leader.title, "1")
        self.assertEqual(self.leader.bio, "Test Bio")
        self.assertEqual(str(self.leader), "Test Leader")
        self.assertEqual(self.leader.get_title_display_name(), "President")
        self.assertTrue(self.leader.image.name.endswith('test_leader.webp'))

    def test_leadership_update(self):
        self.leader.name = "Updated Leader"
        self.leader.title = "2"  # Vice President
        self.leader.save()
        
        updated_leader = Leadership.objects.get(id=self.leader.id)
        self.assertEqual(updated_leader.name, "Updated Leader")
        self.assertEqual(updated_leader.title, "2")
        self.assertEqual(updated_leader.get_title_display_name(), "Vice President")

    def test_leadership_without_optional_fields(self):
        leader_minimal = Leadership.objects.create(
            name="Minimal Leader",
            title="2"  # Vice President
        )
        self.assertEqual(leader_minimal.name, "Minimal Leader")
        self.assertEqual(leader_minimal.title, "2")
        self.assertEqual(leader_minimal.get_title_display_name(), "Vice President")
        self.assertIsNone(leader_minimal.bio)
        self.assertFalse(leader_minimal.image.name)  # Check if image field is empty

    def test_leadership_deletion(self):
        image_path = self.leader.image.name
        leader_id = self.leader.id
        self.leader.delete()
        
        with self.assertRaises(Leadership.DoesNotExist):
            Leadership.objects.get(id=leader_id)
        self.assertEqual(File.objects.filter(filename=image_path).count(), 0)

    def test_leadership_invalid_title(self):
        # Test with invalid title choice
        leader = Leadership(
            name="Invalid Leader",
            title="99"  # Invalid choice
        )
        with self.assertRaises(Exception):
            leader.full_clean()  # This will trigger validation

class FAQModelTest(TestCase):
    def setUp(self):
        self.faq = FAQ.objects.create(
            question="Test Question?",
            answer="Test Answer"
        )

    def test_faq_creation(self):
        self.assertEqual(self.faq.question, "Test Question?")
        self.assertEqual(self.faq.answer, "Test Answer")
        self.assertTrue(isinstance(self.faq.created_at, datetime))
        self.assertEqual(str(self.faq), "Test Question?")

    def test_faq_update(self):
        self.faq.question = "Updated Question?"
        self.faq.answer = "Updated Answer"
        self.faq.save()
        
        updated_faq = FAQ.objects.get(id=self.faq.id)
        self.assertEqual(updated_faq.question, "Updated Question?")
        self.assertEqual(updated_faq.answer, "Updated Answer")

    def test_faq_deletion(self):
        faq_id = self.faq.id
        self.faq.delete()
        
        with self.assertRaises(FAQ.DoesNotExist):
            FAQ.objects.get(id=faq_id)

    def test_faq_unique_question(self):
        with self.assertRaises(Exception):
            FAQ.objects.create(
                question="Test Question?",  # Same question as existing
                answer="Different Answer"
            )

    def test_faq_long_question(self):
        long_question = "x" * 101  # Exceeds 100 character limit
        faq = FAQ(
            question=long_question,
            answer="Test Answer"
        )
        with self.assertRaises(Exception):
            faq.full_clean()  # This will trigger validation


# Additional validation and edge case tests
class ModelValidationTest(TestCase):
    def test_sigs_hex_color_validation(self):
        # Test valid hex colors
        valid_colors = ["#FF5733", "#3B82F6", "#00FF00", "#000000", "#FFFFFF"]
        for color in valid_colors:
            sigs = SIGS.objects.create(
                name=f"SIG {color}",
                slug=f"sig-{color.replace('#', '')}",
                primary_color=color
            )
            self.assertEqual(sigs.primary_color, color)

    def test_sigs_invalid_hex_color(self):
        # Test invalid hex colors - these should raise validation errors
        invalid_colors = ["#GGGGGG", "FF5733", "#FF573", "#FF57333", "red"]
        for color in invalid_colors:
            sigs = SIGS(
                name=f"Invalid SIG {color}",
                slug=f"invalid-sig-{hash(color)}",
                primary_color=color
            )
            with self.assertRaises(Exception):
                sigs.full_clean()  # This will trigger validation

    def test_sponsor_details_max_length(self):
        # Test bio field max length (250 characters)
        long_details = "x" * 251  # Exceeds 250 character limit
        sponsor = Sponsor(
            name="Long Details Sponsor",
            details=long_details
        )
        with self.assertRaises(Exception):
            sponsor.full_clean()  # This will trigger validation

    def test_leadership_bio_max_length(self):
        # Test bio field max length (200 characters)
        long_bio = "x" * 201  # Exceeds 200 character limit
        leader = Leadership(
            name="Long Bio Leader",
            title="1",
            bio=long_bio
        )
        with self.assertRaises(Exception):
            leader.full_clean()  # This will trigger validation

    def test_faq_question_max_length(self):
        # Test question field max length (100 characters)
        long_question = "x" * 101  # Exceeds 100 character limit
        faq = FAQ(
            question=long_question,
            answer="Test Answer"
        )
        with self.assertRaises(Exception):
            faq.full_clean()  # This will trigger validation


class RetiredCohortsAndImpactTest(TestCase):
    def test_routes_are_gone(self):
        for name in ("cohorts", "impact"):
            with self.assertRaises(NoReverseMatch):
                reverse(name)
        self.assertEqual(self.client.get("/cohorts/").status_code, 404)
        self.assertEqual(self.client.get("/impact/").status_code, 404)

    def test_cohort_admin_is_read_only(self):
        admin_user = User.objects.create_superuser("admin", "admin@example.test", "test-pass-123")
        self.client.force_login(admin_user)
        cohort = ACMKekuhaupioCohort.objects.create(
            name="Past Student", semester="Fall 2024", accomplishments="Shipped a project"
        )
        self.assertEqual(self.client.get("/admin/website/acmkekuhaupiocohort/").status_code, 200)
        self.assertEqual(self.client.get("/admin/website/acmkekuhaupiocohort/add/").status_code, 403)
        change_page = self.client.get(f"/admin/website/acmkekuhaupiocohort/{cohort.id}/change/")
        self.assertEqual(change_page.status_code, 200)
        self.assertNotContains(change_page, 'name="_save"')


class EventSIGsTest(TestCase):
    def setUp(self):
        self.webdev = SIGS.objects.create(name="Web Dev", slug="webdev", primary_color="#FF0000")
        self.games = SIGS.objects.create(name="Game Dev", slug="gamedev", primary_color="#00FF00")
        self.event = Event.objects.create(
            title="Halloween Social",
            slug="halloween-social",
            description="Spooky",
            event_date=timezone.now() + timedelta(days=1),
        )

    def test_event_can_have_many_sigs(self):
        self.event.sigs.add(self.webdev, self.games)
        self.assertEqual(set(self.event.sigs.all()), {self.webdev, self.games})
        self.assertIn(self.event, self.webdev.events.all())

    def test_detail_lists_every_sig(self):
        self.event.sigs.add(self.webdev, self.games)
        response = self.client.get(f"/events/{self.event.slug}/")
        self.assertContains(response, 'href="/sigs/webdev/"')
        self.assertContains(response, 'href="/sigs/gamedev/"')

    def test_detail_without_sigs_says_acm(self):
        response = self.client.get(f"/events/{self.event.slug}/")
        self.assertContains(response, "ACM Mānoa")
        self.assertNotContains(response, 'href="/sigs/webdev/"')
        self.assertNotContains(response, 'href="/sigs/gamedev/"')

    def test_events_page_emits_sig_list(self):
        self.event.sigs.add(self.webdev, self.games)
        response = self.client.get("/events/")
        self.assertEqual(response.status_code, 200)
        data = {ev["slug"]: ev for ev in response.context["events_data"]}
        self.assertEqual(sorted(data["halloween-social"]["sigs"]), ["gamedev", "webdev"])

    def test_events_page_event_without_sigs(self):
        response = self.client.get("/events/")
        data = {ev["slug"]: ev for ev in response.context["events_data"]}
        self.assertEqual(data["halloween-social"]["sigs"], [])


class EventSigDataMigrationTest(TransactionTestCase):
    migrate_from = [("website", "0043_eventimage")]
    migrate_to = [("website", "0044_event_sigs")]

    def test_existing_sig_is_kept(self):
        executor = MigrationExecutor(connection)
        executor.migrate(self.migrate_from)
        old_apps = executor.loader.project_state(self.migrate_from).apps
        OldSIGS = old_apps.get_model("website", "SIGS")
        OldEvent = old_apps.get_model("website", "Event")
        sig = OldSIGS.objects.create(name="Web Dev", slug="webdev")
        OldEvent.objects.create(
            title="With SIG", slug="with-sig", description="x",
            event_date=timezone.now(), sig=sig,
        )
        OldEvent.objects.create(
            title="No SIG", slug="no-sig", description="x",
            event_date=timezone.now(),
        )

        executor = MigrationExecutor(connection)
        executor.loader.build_graph()
        executor.migrate(self.migrate_to)
        new_apps = executor.loader.project_state(self.migrate_to).apps
        NewEvent = new_apps.get_model("website", "Event")
        self.assertEqual(
            list(NewEvent.objects.get(slug="with-sig").sigs.values_list("slug", flat=True)),
            ["webdev"],
        )
        self.assertEqual(NewEvent.objects.get(slug="no-sig").sigs.count(), 0)

        # Bring the schema back to the latest migration for later tests
        executor = MigrationExecutor(connection)
        executor.loader.build_graph()
        executor.migrate(executor.loader.graph.leaf_nodes())


class EventHostTest(TestCase):
    def setUp(self):
        self.sig = SIGS.objects.create(name="Web Dev", slug="webdev")
        self.event = Event.objects.create(
            title="Tech Days Booth",
            slug="tech-days-booth",
            description="Outside event",
            event_date=timezone.now() + timedelta(days=1),
        )

    def hosted_by(self):
        response = self.client.get(f"/events/{self.event.slug}/")
        self.assertEqual(response.status_code, 200)
        return response.context["event_sigs"], response.context["event_hosts"], response.context["show_acm"], response

    def test_no_hosts_shows_acm(self):
        sigs, hosts, show_acm, _ = self.hosted_by()
        self.assertEqual((sigs, hosts, show_acm), ([], [], True))

    def test_outside_host_without_acm(self):
        EventHost.objects.create(event=self.event, name="Hawaii Tech Days", url="https://techdays.example.com")
        EventHost.objects.create(event=self.event, name="Defense")
        _, hosts, show_acm, response = self.hosted_by()
        self.assertFalse(show_acm)
        self.assertEqual([h.name for h in hosts], ["Hawaii Tech Days", "Defense"])
        self.assertContains(response, '<a href="https://techdays.example.com" target="_blank" rel="noopener">Hawaii Tech Days</a>')
        self.assertNotContains(response, '<a href="">Defense</a>')
        self.assertContains(response, "Defense")

    def test_hosts_follow_sort_order(self):
        EventHost.objects.create(event=self.event, name="Second", sort_order=2)
        EventHost.objects.create(event=self.event, name="First", sort_order=1)
        _, hosts, _, _ = self.hosted_by()
        self.assertEqual([h.name for h in hosts], ["First", "Second"])

    def test_show_acm_as_host_adds_acm(self):
        self.event.sigs.add(self.sig)
        EventHost.objects.create(event=self.event, name="Defense")
        self.event.show_acm_as_host = True
        self.event.save()
        sigs, hosts, show_acm, response = self.hosted_by()
        self.assertTrue(show_acm)
        self.assertContains(response, 'href="/sigs/webdev/">Web Dev</a>, Defense, ACM Mānoa')

    def test_sig_only_does_not_show_acm(self):
        self.event.sigs.add(self.sig)
        _, _, show_acm, _ = self.hosted_by()
        self.assertFalse(show_acm)

    def test_deleting_event_deletes_hosts(self):
        EventHost.objects.create(event=self.event, name="Defense")
        self.event.delete()
        self.assertEqual(EventHost.objects.count(), 0)


class EventImageTest(TestCase):
    def setUp(self):
        self.event = Event.objects.create(
            title="Photo Event",
            slug="photo-event",
            description="Lots of photos",
            event_date=timezone.now() + timedelta(days=1),
            image=SimpleUploadedFile("primary.webp", b"primary", content_type="image/webp"),
        )

    def add_image(self, name, sort_order):
        return EventImage.objects.create(
            event=self.event,
            image=SimpleUploadedFile(name, b"extra", content_type="image/webp"),
            sort_order=sort_order,
        )

    def test_images_ordered_by_sort_order(self):
        second = self.add_image("second.webp", 2)
        first = self.add_image("first.webp", 1)
        self.assertEqual(list(self.event.images.all()), [first, second])

    def test_deleting_extra_image_removes_file(self):
        extra = self.add_image("extra.webp", 0)
        name = extra.image.name
        self.assertEqual(File.objects.filter(filename=name).count(), 1)
        extra.delete()
        self.assertEqual(File.objects.filter(filename=name).count(), 0)
        self.assertTrue(Event.objects.filter(id=self.event.id).exists())

    def test_deleting_event_removes_extra_image_files(self):
        name = self.add_image("extra.webp", 0).image.name
        self.event.delete()
        self.assertEqual(EventImage.objects.count(), 0)
        self.assertEqual(File.objects.filter(filename=name).count(), 0)

    def test_detail_page_shows_primary_then_extras(self):
        self.add_image("later.webp", 5)
        self.add_image("sooner.webp", 1)
        response = self.client.get(f"/events/{self.event.slug}/")
        self.assertEqual(response.status_code, 200)
        body = response.content.decode()
        self.assertEqual(body.count('class="ev-photo"'), 3)
        self.assertNotIn("ev-placeholder", body)
        self.assertLess(body.index("primary"), body.index("sooner"))
        self.assertLess(body.index("sooner"), body.index("later"))

    def test_detail_page_placeholder_when_no_images(self):
        event = Event.objects.create(
            title="Bare Event",
            slug="bare-event",
            description="No photos",
            event_date=timezone.now() + timedelta(days=1),
        )
        response = self.client.get(f"/events/{event.slug}/")
        self.assertContains(response, "ev-placeholder")
        self.assertContains(response, 'class="ev-photo"', count=1)


class EventRSVPLinkTest(TestCase):
    def setUp(self):
        self.event = Event.objects.create(
            title="RSVP Event",
            slug="rsvp-event",
            description="Come hang out",
            event_date=timezone.now() + timedelta(days=1),
        )

    def test_rsvp_link_defaults_blank(self):
        self.assertEqual(self.event.rsvp_link, "")

    def test_no_rsvp_button_without_link(self):
        response = self.client.get(f"/events/{self.event.slug}/")
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, ">RSVP<")

    def test_rsvp_buttons_with_link(self):
        self.event.rsvp_link = "https://forms.example.com/rsvp"
        self.event.save()
        response = self.client.get(f"/events/{self.event.slug}/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'href="https://forms.example.com/rsvp"', count=2)
        self.assertContains(response, ">RSVP<", count=2)
