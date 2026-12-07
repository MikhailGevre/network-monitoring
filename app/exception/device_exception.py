class DeviceNotFoundError(Exception):
    pass

class DeviceAlreadyExistsError(Exception):
    pass

class InvalidIpAddressError(Exception):
    pass

class DeviceBatchValidationError(Exception):
    pass