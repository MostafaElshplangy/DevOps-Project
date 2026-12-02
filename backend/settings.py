# أضف 'corsheaders' إلى INSTALLED_APPS
INSTALLED_APPS = [
    "apps.cart",
    ...,
    'rest_framework',
    'corsheaders',
    'app', # اسم تطبيق الـ Django الخاص بك
]

# أضف 'corsheaders.middleware.CorsMiddleware' في بداية MIDDLEWARE
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    ...,
    'django.middleware.common.CommonMiddleware',
]

# السماح بالاتصالات (يمكن ضبطها بدقة لاحقاً للإنتاج)
CORS_ALLOW_ALL_ORIGINS = True

# إعدادات قاعدة البيانات لتتصل بـ Docker PostgreSQL
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': os.environ.get('DB_NAME', 'novacart'),
        'USER': os.environ.get('DB_USER', 'novacart_user'),
        'PASSWORD': os.environ.get('DB_PASSWORD', 'novacart_password'),
        'HOST': os.environ.get('DB_HOST', 'postgres_db'),
        'PORT': os.environ.get('DB_PORT', '5432'),
    }
}
