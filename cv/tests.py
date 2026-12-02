from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Member


class DeploymentTests(TestCase):
    def test_health_returns_200_without_login(self):
        response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("ok", response.content.decode())

    def test_builder_requires_login(self):
        response = self.client.get(reverse("builder"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response["Location"])

    def test_team_page_is_public_and_lists_members(self):
        Member.objects.create(name="Ayya", nim="102022400216", role="System Analyst")
        Member.objects.create(name="Budi", role="DevOps", display_order=1)
        response = self.client.get(reverse("team"))
        self.assertEqual(response.status_code, 200)
        body = response.content.decode()
        self.assertIn("Ayya", body)
        self.assertIn("102022400216", body)
        self.assertIn("Budi", body)

    def test_team_page_escapes_member_names(self):
        Member.objects.create(name="<script>alert(1)</script>")
        body = self.client.get(reverse("team")).content.decode()
        self.assertNotIn("<script>alert(1)</script>", body)

    @override_settings(INSTANCE_ID="2")
    def test_instance_badge_and_header_show_instance(self):
        response = self.client.get(reverse("team"))
        self.assertIn("Served by instance <strong>2</strong>", response.content.decode())
        self.assertEqual(response["X-Served-By-Instance"], "2")

    @override_settings(INSTANCE_ID="")
    def test_no_badge_when_instance_unset(self):
        response = self.client.get(reverse("team"))
        self.assertNotIn("Served by instance", response.content.decode())
        self.assertNotIn("X-Served-By-Instance", response)

    @override_settings(INSTANCE_ID="1")
    def test_builder_shows_badge_and_menu_after_login(self):
        user = get_user_model().objects.create_user("tester", password="pw-12345-xyz")
        self.client.force_login(user)
        body = self.client.get(reverse("builder")).content.decode()
        self.assertIn("Served by instance <strong>1</strong>", body)
        self.assertIn(reverse("team"), body)
        self.assertIn("Log out", body)
