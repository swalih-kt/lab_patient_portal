from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path("", views.search, name="patient_search"),
    path("pdf/<int:pk>/", views.patient_pdf, name="patient_pdf"),
    path("upload-tsv/", views.upload_patient_tsv, name="upload_patient_tsv"),
    path("login/", auth_views.LoginView.as_view(
        template_name="registration/login.html"
    ), name="login"),

    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
]
