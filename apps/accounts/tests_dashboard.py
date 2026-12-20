from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse
from django.utils import translation

DASHBOARD_FA = "\u062f\u0627\u0634\u0628\u0648\u0631\u062f"


def en_url(name, *args):
    with translation.override("en"):
        return reverse("dashboard:" + name, args=args)


def fa_url(name, *args):
    with translation.override("fa"):
        return reverse("dashboard:" + name, args=args)


def make_user(username, staff=False, superuser=False):
    model = get_user_model()
    if superuser:
        return model.objects.create_superuser(
            username=username,
            email=username + "@example.com",
            password="Str0ng!Pass123",
        )
    user = model.objects.create_user(
        username=username,
        email=username + "@example.com",
        password="Str0ng!Pass123",
    )
    if staff:
        user.is_staff = True
        user.save(update_fields=["is_staff"])
    return user


class DashboardAccessTests(TestCase):
    def test_anonymous_redirected_to_login(self):
        response = self.client.get(en_url("home"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/en/accounts/login/", response.url)
        self.assertIn("next=", response.url)
        self.assertIn("/en/dashboard/", response.url)

    def test_non_staff_gets_403(self):
        self.client.force_login(make_user("customer"))
        response = self.client.get(en_url("home"))
        self.assertEqual(response.status_code, 403)

    def test_staff_can_access_all_pages(self):
        self.client.force_login(make_user("manager", staff=True))
        for name in (
            "home",
            "product_list",
            "brand_list",
            "category_list",
            "user_list",
            "order_list",
            "report",
        ):
            response = self.client.get(en_url(name))
            self.assertEqual(response.status_code, 200, name)

    def test_state_changing_get_rejected(self):
        self.client.force_login(make_user("manager", staff=True))
        response = self.client.get(en_url("user_toggle", 1))
        self.assertEqual(response.status_code, 405)

    def test_post_requires_csrf(self):
        staff = make_user("manager", staff=True)
        client = Client(enforce_csrf_checks=True)
        client.force_login(staff)
        response = client.post(en_url("user_toggle", staff.pk + 1))
        self.assertEqual(response.status_code, 403)

    def test_persian_and_english_rendering(self):
        self.client.force_login(make_user("manager", staff=True))
        fa = self.client.get(fa_url("home"))
        self.assertEqual(fa.status_code, 200)
        self.assertContains(fa, 'dir="rtl"')
        self.assertContains(fa, DASHBOARD_FA)
        en = self.client.get(en_url("home"))
        self.assertContains(en, 'dir="ltr"')
        self.assertContains(en, "Dashboard overview")


class DashboardUserTests(TestCase):
    def setUp(self):
        self.staff = make_user("manager", staff=True)
        self.client.force_login(self.staff)

    def test_user_list_and_search(self):
        make_user("alice")
        make_user("bob")
        response = self.client.get(en_url("user_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "alice")
        filtered = self.client.get(en_url("user_list"), {"q": "alice"})
        self.assertContains(filtered, "alice")
        self.assertNotContains(filtered, "bob")

    def test_activate_deactivate_user(self):
        target = make_user("target")
        self.client.post(en_url("user_toggle", target.pk))
        target.refresh_from_db()
        self.assertFalse(target.is_active)
        self.client.post(en_url("user_toggle", target.pk))
        target.refresh_from_db()
        self.assertTrue(target.is_active)

    def test_superuser_protection(self):
        admin = make_user("rootadmin", superuser=True)
        self.client.post(en_url("user_toggle", admin.pk))
        admin.refresh_from_db()
        self.assertTrue(admin.is_active)
        self.assertTrue(admin.is_superuser)

    def test_self_deactivation_prevented(self):
        self.client.post(en_url("user_toggle", self.staff.pk))
        self.staff.refresh_from_db()
        self.assertTrue(self.staff.is_active)

    def test_privilege_escalation_prevented(self):
        target = make_user("target")
        self.client.post(
            en_url("user_toggle", target.pk),
            {"is_staff": "True", "is_superuser": "True"},
        )
        target.refresh_from_db()
        self.assertFalse(target.is_staff)
        self.assertFalse(target.is_superuser)

    def test_password_hash_not_exposed(self):
        response = self.client.get(en_url("user_list"))
        self.assertNotContains(response, self.staff.password)
