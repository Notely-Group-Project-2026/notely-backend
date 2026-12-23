from .models import User


def register_user(*, username: str, email: str, password: str) -> User:
    """Create a new user. The password is hashed by `create_user`."""
    return User.objects.create_user(username=username, email=email, password=password)
