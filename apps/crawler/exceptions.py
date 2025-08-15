class TokenExpiredError(Exception):
    """Raised when social media token has expired"""
    pass

class RateLimitExceededError(Exception):
    """Raised when API rate limit is exceeded"""
    pass

class PlatformAPIError(Exception):
    """Raised when social media API returns an error"""
    pass
