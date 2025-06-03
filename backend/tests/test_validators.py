import pytest
from utils.validators import validate_password, validate_username, validate_tweet_content

class TestPasswordValidator:
    def test_valid_password(self):
        """Test that valid passwords pass validation"""
        valid_passwords = [
            "Password123",
            "Complex1Password",
            "1SuperSecure",
            "Pass123!@#"
        ]
        for password in valid_passwords:
            validate_password(password)  # Should not raise any exception

    def test_password_too_short(self):
        """Test that passwords shorter than 8 characters are rejected"""
        with pytest.raises(ValueError) as exc:
            validate_password("Pass1")
        assert "at least 8 characters" in str(exc.value)

    def test_password_no_letters(self):
        """Test that passwords without letters are rejected"""
        with pytest.raises(ValueError) as exc:
            validate_password("12345678")
        assert "at least one letter" in str(exc.value)

    def test_password_no_numbers(self):
        """Test that passwords without numbers are rejected"""
        with pytest.raises(ValueError) as exc:
            validate_password("Password")
        assert "at least one number" in str(exc.value)

class TestUsernameValidator:
    def test_valid_username(self):
        """Test that valid usernames pass validation"""
        valid_usernames = [
            "user123",
            "testuser",
            "User123",
            "abc123",
            "UPPERCASE123",
            "123456789"
        ]
        for username in valid_usernames:
            validate_username(username)  # Should not raise any exception

    def test_username_too_short(self):
        """Test that usernames shorter than 3 characters are rejected"""
        with pytest.raises(ValueError) as exc:
            validate_username("ab")
        assert "at least 3 characters" in str(exc.value)

    def test_username_too_long(self):
        """Test that usernames longer than 30 characters are rejected"""
        long_username = "a" * 31
        with pytest.raises(ValueError) as exc:
            validate_username(long_username)
        assert "less than 30 characters" in str(exc.value)

    def test_username_special_characters(self):
        """Test that usernames with special characters are rejected"""
        invalid_usernames = [
            "user@123",
            "test.user",
            "user name",
            "user!123",
            "user#123"
        ]
        for username in invalid_usernames:
            with pytest.raises(ValueError) as exc:
                validate_username(username)
            assert "only contain letters and numbers" in str(exc.value)

    def test_username_empty(self):
        """Test that empty usernames are rejected"""
        with pytest.raises(ValueError) as exc:
            validate_username("")
        assert "at least 3 characters" in str(exc.value)

    def test_username_none(self):
        """Test that None usernames are rejected"""
        with pytest.raises(ValueError) as exc:
            validate_username(None)
        assert "at least 3 characters" in str(exc.value)

class TestTweetContentValidator:
    def test_valid_tweet_content(self):
        """Test that valid tweet content passes validation"""
        valid_contents = [
            "Hello, world!",
            "A" * 280,  # Maximum length
            "This is a normal tweet.",
            "1234567890"
        ]
        for content in valid_contents:
            validate_tweet_content(content)  # Should not raise any exception

    def test_tweet_too_long(self):
        """Test that tweets longer than 280 characters are rejected"""
        long_content = "A" * 281
        with pytest.raises(ValueError) as exc:
            validate_tweet_content(long_content)
        assert "maximum length of 280 characters" in str(exc.value)

    def test_custom_max_length(self):
        """Test that custom max length is respected"""
        content = "A" * 51
        # Should pass with default max length
        validate_tweet_content(content)
        
        # Should fail with custom max length of 50
        with pytest.raises(ValueError) as exc:
            validate_tweet_content(content, max_length=50)
        assert "maximum length of 50 characters" in str(exc.value)

    def test_empty_tweet(self):
        """Test that empty tweets are allowed"""
        validate_tweet_content("")  # Should not raise any exception 