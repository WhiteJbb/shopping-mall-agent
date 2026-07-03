class ServiceError(Exception):
    status_code = 400


class NotFoundError(ServiceError):
    status_code = 404


class ServiceValidationError(ServiceError):
    status_code = 400


class ConflictError(ServiceError):
    status_code = 409


class UnauthorizedError(ServiceError):
    status_code = 401


class ProviderUnavailableError(ServiceError):
    status_code = 503
