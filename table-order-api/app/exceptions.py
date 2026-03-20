from fastapi import HTTPException


class AppException(HTTPException):
    def __init__(self, status_code: int, error_code: str, message: str, detail: dict | None = None):
        self.error_code = error_code
        self.message = message
        self.error_detail = detail
        super().__init__(status_code=status_code, detail={
            "error_code": error_code,
            "message": message,
            "detail": detail or {},
        })
