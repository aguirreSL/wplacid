"""
URL configuration for core project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from draw import views
from django.http import HttpResponse

def test_endpoint(request):
    return HttpResponse("<h1>WPlacid is working!</h1><p>Server is running correctly.</p><p><a href='/login/'>Login</a> | <a href='/register/'>Register</a></p>")

urlpatterns = [
    path('admin/', admin.site.urls),
    path('test/', test_endpoint),  # Test endpoint that doesn't require login
    path('', views.index),
    path('register/', views.register),
    path('login/', views.login),
    path('profile/', views.profile),
    path('admin/users/', views.admin_users),
    path('admin/delete_user/', views.delete_user),
    path('backup/', views.backup_grid_view),
    path('backup/download/', views.download_backup),
    path('backup/status/', views.backup_status),
    path('logout/', views.logout),
    # Favorite pixels API
    path('get_favorite_pixels', views.get_favorite_pixels),
    path('add_favorite_pixel', views.add_favorite_pixel),
    path('remove_favorite_pixel', views.remove_favorite_pixel),
]
