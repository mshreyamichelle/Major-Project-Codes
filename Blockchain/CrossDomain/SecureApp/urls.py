from django.urls import path

from . import views

urlpatterns = [path("index.html", views.index, name="index"),
	       path('AdminLogin.html', views.AdminLogin, name="AdminLogin"), 
	       path('AdminLoginAction', views.AdminLoginAction, name="AdminLoginAction"),
	       path('UserLogin.html', views.UserLogin, name="UserLogin"), 
	       path('UserLoginAction', views.UserLoginAction, name="UserLoginAction"),
	       path('AddUser.html', views.AddUser, name="AddUser"),
	       path('AddUserAction', views.AddUserAction, name="AddUserAction"),
	       path('ViewUser', views.ViewUser, name="ViewUser"), 
	       path('ViewData', views.ViewData, name="ViewData"),
	       path('UploadData.html', views.UploadData, name="UploadData"),
	       path('UploadDataAction', views.UploadDataAction, name="UploadDataAction"),
	       path('AccessData', views.AccessData, name="AccessData"),
	       path('Graph', views.Graph, name="Graph"),	       
	       path('DownloadFileAction', views.DownloadFileAction, name="DownloadFileAction"),
]