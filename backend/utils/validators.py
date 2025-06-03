import re

def validate_password(password):
    """
    Validate password meets minimum requirements.
    """
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long.")
    
    if not any(c.isalpha() for c in password):
        raise ValueError("Password must contain at least one letter.")
    
    if not any(c.isdigit() for c in password):
        raise ValueError("Password must contain at least one number.")

def validate_username(username):
    """
    Validate username meets requirements.
    """
    if not username or len(username) < 3:
        raise ValueError("Username must be at least 3 characters long")
    
    if len(username) > 30:
        raise ValueError("Username must be less than 30 characters")
    
    if not username.isalnum():
        raise ValueError("Username can only contain letters and numbers")

def validate_tweet_content(content, max_length=280):
    """
    Validate that tweet content does not exceed max length.
    """
    if len(content) > max_length:
        raise ValueError(f"Tweet exceeds maximum length of {max_length} characters.")
