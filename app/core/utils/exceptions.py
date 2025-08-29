class DentalMapBaseException(Exception):
    """Base exception for Dental Map Bot"""
    def __init__(self, message: str = None, error_code: str = None):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)

class ValidationException(DentalMapBaseException):
    """Raised when validation fails"""
    pass

class UserNotFoundException(DentalMapBaseException):
    """Raised when user is not found"""
    pass

class UserAlreadyExistsException(DentalMapBaseException):
    """Raised when user already exists"""
    pass

class DentistNotFoundException(DentalMapBaseException):
    """Raised when dentist is not found"""
    pass

class DentistNotApprovedException(DentalMapBaseException):
    """Raised when dentist is not approved"""
    pass

class DentistSubscriptionExpiredException(DentalMapBaseException):
    """Raised when dentist subscription has expired"""
    pass

class AppointmentNotFoundException(DentalMapBaseException):
    """Raised when appointment is not found"""
    pass

class AppointmentNotAvailableException(DentalMapBaseException):
    """Raised when appointment slot is not available"""
    pass

class AppointmentAlreadyBookedException(DentalMapBaseException):
    """Raised when appointment slot is already booked"""
    pass

class AppointmentPastDueException(DentalMapBaseException):
    """Raised when trying to book appointment in the past"""
    pass

class PaymentNotFoundException(DentalMapBaseException):
    """Raised when payment is not found"""
    pass

class PaymentFailedException(DentalMapBaseException):
    """Raised when payment fails"""
    pass

class PaymentAlreadyProcessedException(DentalMapBaseException):
    """Raised when payment is already processed"""
    pass

class ReviewNotFoundException(DentalMapBaseException):
    """Raised when review is not found"""
    pass

class ReviewAlreadyExistsException(DentalMapBaseException):
    """Raised when review already exists for appointment"""
    pass

class AdminNotFoundException(DentalMapBaseException):
    """Raised when admin is not found"""
    pass

class AccessDeniedException(DentalMapBaseException):
    """Raised when access is denied"""
    pass

class InsufficientPermissionsException(DentalMapBaseException):
    """Raised when user doesn't have required permissions"""
    pass

class NotificationNotFoundException(DentalMapBaseException):
    """Raised when notification is not found"""
    pass

class ExternalAPIException(DentalMapBaseException):
    """Raised when external API call fails"""
    pass

class DatabaseException(DentalMapBaseException):
    """Raised when database operation fails"""
    pass

class FileUploadException(DentalMapBaseException):
    """Raised when file upload fails"""
    pass

class InvalidFileFormatException(DentalMapBaseException):
    """Raised when file format is invalid"""
    pass

class FileSizeExceededException(DentalMapBaseException):
    """Raised when file size exceeds limit"""
    pass

class RateLimitExceededException(DentalMapBaseException):
    """Raised when rate limit is exceeded"""
    pass

class ServiceUnavailableException(DentalMapBaseException):
    """Raised when service is temporarily unavailable"""
    pass

class ConfigurationException(DentalMapBaseException):
    """Raised when configuration is invalid"""
    pass

class LocationNotFoundException(DentalMapBaseException):
    """Raised when location is not found"""
    pass

class InvalidLocationException(DentalMapBaseException):
    """Raised when location coordinates are invalid"""
    pass

class ScheduleConflictException(DentalMapBaseException):
    """Raised when there's a scheduling conflict"""
    pass

class BusinessHoursException(DentalMapBaseException):
    """Raised when operation is outside business hours"""
    pass