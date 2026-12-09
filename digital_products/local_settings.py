DEBUG = True
IS_DEVEL = True

ALLOWED_HOSTS = [
    'digital-products2.onrender.com',
    'localhost',
    '127.0.0.1',
]

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'

EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_USE_SSL = False

EMAIL_HOST_USER = 'azadyasin100@gmail.com'
EMAIL_HOST_PASSWORD = 'ctky xsfx sjfv lawh'

DEFAULT_FROM_EMAIL = EMAIL_HOST_USER
