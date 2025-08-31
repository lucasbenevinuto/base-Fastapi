import re
from typing import Optional


class CommonValidators:
    @staticmethod
    def validate_name(value: Optional[str]) -> Optional[str]:
        """Validate name field with common rules"""
        if value is None:
            return None
            
        if not value.strip():
            raise ValueError('Name cannot be empty or just whitespace')
        
        cleaned_value = value.strip()
        
        if not re.match(r'^[a-zA-ZÀ-ÿ\s]+$', cleaned_value):
            raise ValueError('Name can only contain letters and spaces')
        
        if len(cleaned_value) < 2:
            raise ValueError('Name must have at least 2 characters')
        
        if len(cleaned_value) > 100:
            raise ValueError('Name cannot exceed 100 characters')
        
        return cleaned_value

    @staticmethod
    def validate_email(value: Optional[str]) -> Optional[str]:
        """Validate email field with common rules"""
        if value is None:
            return None
            
        if not value or '@' not in str(value):
            raise ValueError('Invalid email format')
        
        # Additional email validation can be added here
        email_str = str(value).lower().strip()
        
        # Basic email regex validation
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email_str):
            raise ValueError('Invalid email format')
        
        return email_str

    @staticmethod
    def validate_positive_integer(value: int, field_name: str = "Value") -> int:
        """Validate positive integer"""
        if value <= 0:
            raise ValueError(f'{field_name} must be positive')
        return value

    @staticmethod
    def validate_non_negative_integer(value: int, field_name: str = "Value") -> int:
        """Validate non-negative integer"""
        if value < 0:
            raise ValueError(f'{field_name} must be non-negative')
        return value

    @staticmethod
    def validate_string_length(value: str, min_length: int = 1, max_length: int = 255, field_name: str = "Field") -> str:
        """Validate string length"""
        if len(value) < min_length:
            raise ValueError(f'{field_name} must have at least {min_length} characters')
        
        if len(value) > max_length:
            raise ValueError(f'{field_name} cannot exceed {max_length} characters')
        
        return value


class UserValidators:
    @staticmethod
    def validate_user_name(value: Optional[str]) -> Optional[str]:
        """Specific validation for user names"""
        return CommonValidators.validate_name(value)

    @staticmethod
    def validate_user_email(value: Optional[str]) -> Optional[str]:
        """Specific validation for user emails"""
        return CommonValidators.validate_email(value)