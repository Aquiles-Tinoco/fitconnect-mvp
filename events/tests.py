from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone
from django.urls import reverse

from .models import Event, Notification


class EventModelUnitTests(TestCase):

    def setUp(self):
        """Create reusable test data before each test."""

        self.organiser = User.objects.create_user(
            username="testorganiser",
            password="TestPassword123",
        )

        self.participant = User.objects.create_user(
            username="testparticipant",
            password="TestPassword123",
        )

        self.event = Event.objects.create(
            title="Morning Yoga",
            description="A yoga class for beginners",
            location="London",
            date=timezone.now() + timedelta(days=1),
            capacity=5,
            organiser=self.organiser,
        )

    def test_event_is_created(self):
        """Check that an Event object is created correctly."""

        self.assertEqual(self.event.title, "Morning Yoga")
        self.assertEqual(self.event.location, "London")
        self.assertEqual(self.event.capacity, 5)
        self.assertEqual(self.event.organiser, self.organiser)

    def test_spaces_remaining_when_event_is_empty(self):
        """An event with no participants should have full capacity."""

        self.assertEqual(self.event.spaces_remaining, 5)

    def test_spaces_remaining_after_user_joins(self):
        """Spaces remaining should decrease when a participant joins."""

        self.event.participants.add(self.participant)

        self.assertEqual(self.event.spaces_remaining, 4)

    def test_event_is_not_full(self):
        """An event below capacity should not be full."""

        self.assertFalse(self.event.is_full)

    def test_event_is_full(self):
        """An event should be full when participants equal capacity."""

        self.event.capacity = 1
        self.event.save()

        self.event.participants.add(self.participant)

        self.assertTrue(self.event.is_full)
        self.assertEqual(self.event.spaces_remaining, 0)

class RSVPIntegrationTests(TestCase):

    def setUp(self):
        """Create users and an event before each integration test."""

        self.organiser = User.objects.create_user(
            username="organiser",
            password="TestPassword123",
        )

        self.participant = User.objects.create_user(
            username="participant",
            password="TestPassword123",
        )

        self.event = Event.objects.create(
            title="Running Club",
            description="A five-kilometre group run",
            location="Hyde Park",
            date=timezone.now() + timedelta(days=1),
            capacity=2,
            organiser=self.organiser,
        )

        self.rsvp_url = reverse(
            "events:toggle_rsvp",
            args=[self.event.id],
        )

    def test_logged_in_user_can_join_event(self):
        """Test URL, view, authentication and database together."""

        logged_in = self.client.login(
            username="participant",
            password="TestPassword123",
        )

        self.assertTrue(logged_in)

        response = self.client.post(self.rsvp_url)

        self.event.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            self.event.participants.filter(
                id=self.participant.id
            ).exists()
        )
        self.assertEqual(self.event.spaces_remaining, 1)

    def test_joining_event_creates_notification(self):
        """Joining an event should create an in-app notification."""

        self.client.login(
            username="participant",
            password="TestPassword123",
        )

        self.client.post(self.rsvp_url)

        notification = Notification.objects.filter(
            recipient=self.participant,
            event=self.event,
        ).first()

        self.assertIsNotNone(notification)
        self.assertEqual(
            notification.message,
            "You have joined 'Running Club'.",
        )
    def test_cancelling_rsvp_creates_notification(self):
        """Cancelling an RSVP should create an in-app notification."""

        self.event.participants.add(self.participant)

        self.client.login(
            username="participant",
            password="TestPassword123",
        )

        self.client.post(self.rsvp_url)

        notification = Notification.objects.filter(
            recipient=self.participant,
            event=self.event,
        ).first()

        self.assertIsNotNone(notification)
        self.assertEqual(
            notification.message,
            "Your RSVP for 'Running Club' has been cancelled.",
        )
    

    def test_logged_in_user_can_cancel_rsvp(self):
        """A second POST should cancel the existing RSVP."""

        self.event.participants.add(self.participant)

        self.client.login(
            username="participant",
            password="TestPassword123",
        )

        response = self.client.post(self.rsvp_url)

        self.event.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            self.event.participants.filter(
                id=self.participant.id
            ).exists()
        )
        self.assertEqual(self.event.spaces_remaining, 2)

    def test_logged_out_user_is_redirected_to_login(self):
        """An unauthenticated user must not be added."""

        response = self.client.post(self.rsvp_url)

        self.event.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.url)
        self.assertEqual(self.event.participants.count(), 0)

    def test_user_cannot_join_full_event(self):
        """The RSVP view must respect the event capacity."""

        self.event.capacity = 1
        self.event.participants.add(self.organiser)
        self.event.save()

        self.client.login(
            username="participant",
            password="TestPassword123",
        )

        response = self.client.post(self.rsvp_url)

        self.event.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertFalse(
            self.event.participants.filter(
                id=self.participant.id
            ).exists()
        )
        self.assertTrue(self.event.is_full)
        self.assertEqual(self.event.spaces_remaining, 0)
