import os
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'local-lab-only-not-for-production')
DEBUG = False
ALLOWED_HOSTS = ['localhost', '127.0.0.1']
ROOT_URLCONF = 'lab.urls'
INSTALLED_APPS = []
MIDDLEWARE = []
