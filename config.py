import os


class Config:
    DB_HOST = os.getenv('FSTR_DB_HOST', 'localhost')
    DB_PORT = os.getenv('FSTR_DB_PORT', '5432')
    DB_LOGIN = os.getenv('FSTR_DB_LOGIN', 'Admin')
    DB_PASS = os.getenv('FSTR_DB_PASS', 'Admin12345')
    DB_NAME = os.getenv('FSTR_DB_NAME', 'mountain_passes')

    # Настройки для production
    DEBUG = False
    HOST = '127.0.0.1'
    PORT = 10000