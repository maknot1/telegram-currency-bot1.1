class APIException(Exception):
    """Ошибка, связанная с API или вводом пользователя"""
    def __init__(self, message):
        super().__init__(message)
        self.message = message