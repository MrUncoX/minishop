from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import translation

User = get_user_model()

REGISTRATION_DATA = {
    'username': 'newuser',
    'email': 'newuser@example.com',
    'password1': 'Str0ng!Pass123',
    'password2': 'Str0ng!Pass123',
}


def create_user(username='member', email='member@example.com'):
    return User.objects.create_user(
        username=username,
        email=email,
        password='Str0ng!Pass123',
    )


class RegistrationTests(TestCase):
    def test_successful_registration(self):
        response = self.client.post(reverse('accounts:register'), REGISTRATION_DATA)
        self.assertRedirects(response, reverse('accounts:login'))
        user = User.objects.get(username='newuser')
        self.assertEqual(user.email, 'newuser@example.com')
        self.assertTrue(user.check_password('Str0ng!Pass123'))
        self.assertNotEqual(user.password, 'Str0ng!Pass123')

    def test_duplicate_email_rejected(self):
        create_user(username='olduser', email='taken@example.com')
        data = dict(REGISTRATION_DATA, username='another', email='taken@example.com')
        with translation.override('en'):
            response = self.client.post(reverse('accounts:register'), data)
            self.assertIn('already exists', str(response.context['form'].errors['email']))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='another').exists())

    def test_duplicate_email_case_insensitive(self):
        create_user(username='olduser', email='Taken@example.com')
        data = dict(REGISTRATION_DATA, email='taken@example.com')
        self.client.post(reverse('accounts:register'), data)
        self.assertFalse(User.objects.filter(username='newuser').exists())

    def test_password_mismatch(self):
        data = dict(REGISTRATION_DATA, password2='Different!Pass123')
        with translation.override('en'):
            response = self.client.post(reverse('accounts:register'), data)
            self.assertIn('password2', response.context['form'].errors)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username='newuser').exists())


class LoginTests(TestCase):
    def setUp(self):
        self.user = create_user()

    def test_successful_login(self):
        response = self.client.post(
            reverse('accounts:login'),
            {'username': 'member', 'password': 'Str0ng!Pass123'},
        )
        self.assertRedirects(response, reverse('accounts:profile'))
        self.assertEqual(int(self.client.session['_auth_user_id']), self.user.pk)

    def test_invalid_login(self):
        response = self.client.post(
            reverse('accounts:login'),
            {'username': 'member', 'password': 'Wrong!Pass123'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertTrue(response.context['form'].errors)


class LogoutTests(TestCase):
    def setUp(self):
        self.user = create_user()

    def test_successful_logout(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('accounts:logout'))
        self.assertRedirects(response, reverse('accounts:login'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_logout_requires_post(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse('accounts:logout'))
        self.assertEqual(response.status_code, 405)


class AccessTests(TestCase):
    def test_anonymous_profile_redirects_to_login(self):
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse('accounts:login'), response.url)
        self.assertIn('next=', response.url)

    def test_authenticated_profile_access(self):
        user = create_user()
        self.client.force_login(user)
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, user.username)

    def test_authenticated_user_redirected_from_register(self):
        self.client.force_login(create_user())
        response = self.client.get(reverse('accounts:register'))
        self.assertRedirects(response, reverse('accounts:profile'))

    def test_authenticated_user_redirected_from_login(self):
        self.client.force_login(create_user())
        response = self.client.get(reverse('accounts:login'))
        self.assertRedirects(response, reverse('accounts:profile'))
