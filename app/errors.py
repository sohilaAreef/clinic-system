class AppError(Exception):
    def __init__(self, message="حدث خطأ غير متوقع."):
        super().__init__(message)
        self.message = message


class DatabaseUnavailable(AppError):
    pass


class DatabaseFailure(AppError):
    pass


class PatientNotFound(AppError):
    pass


class ArchivedPatient(AppError):
    pass


class DuplicateNationalId(AppError):
    pass


class ValidationFailed(AppError):
    def __init__(self, errors):
        super().__init__("بعض البيانات غير صحيحة.")
        self.errors = errors  # {اسم_الحقل: رسالة}


class PossibleDuplicate(AppError):
    def __init__(self, matches):
        super().__init__("رقم الموبايل مسجل لمريض آخر.")
        self.matches = matches