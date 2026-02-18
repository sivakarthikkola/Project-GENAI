"""
URL configuration for Generative_AI_for_Diagrams_as_Code_and_Code_as_Diagrams project.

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
from . import views as mainView
from admins import views as admins
from users import views as usr
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),

    # Main Views
    path("", mainView.index, name="base"),
    path("AdminLogin/", mainView.AdminLogin, name="AdminLogin"),
    path("UserLogin/", mainView.UserLogin, name="UserLogin"),
    path("UserRegister/", mainView.UserRegister, name="UserRegister"),

    # Admin Views
    path("AdminHome/", admins.adminHome, name="AdminHome"),
    path("adminlogin/", admins.adminLoginCheck, name="AdminLoginCheck"),
    path("RegisterUsersView/", admins.RegisterUsersView, name="RegisterUsersView"),
    path("ActivaUsers/", admins.activateUser, name="ActivaUsers"),
    path("deactivate_user/", admins.DeactivateUsers, name="deactivate_user"),
    path("delete_user/", admins.deleteUser, name="delete_user"),

    # User Views
    path("UserHome/", usr.UserHome, name="UserHome"),
    path('generate/', usr.code_to_diagram_view, name='generate_docs'),
    path('diagram-to-code/', usr.diagram_to_code_view, name='diagram_to_code'),
    path("register/", usr.UserRegisterActions, name="register"),
    path("UserLoginCheck/", usr.UserLoginCheck, name="UserLoginCheck"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
