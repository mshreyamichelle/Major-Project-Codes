from django.urls import path
from . import views

urlpatterns = [

    # 🏠 HOME
    path('', views.index, name='home'),
    path('index', views.index, name='index'),

    # 🔐 ADMIN
    path('AdminLogin', views.AdminLogin, name="AdminLogin"),
    path('AdminLoginAction', views.AdminLoginAction, name="AdminLoginAction"),
    path('AdminScreen', views.AdminScreen, name="AdminScreen"),

    # 👤 USER AUTH
    path('UserLogin', views.UserLogin, name="UserLogin"),
    path('UserLoginAction', views.UserLoginAction, name="UserLoginAction"),
    path('UserScreen', views.UserScreen, name='UserScreen'),

    # 👥 USER MANAGEMENT
    path('AddUser', views.AddUser, name="AddUser"),
    path('AddUserAction', views.AddUserAction, name="AddUserAction"),
    path('ViewUser', views.ViewUser, name="ViewUser"),

    # 📂 DATA MANAGEMENT
    path('UploadData', views.UploadData, name="UploadData"),
    path('UploadDataAction', views.UploadDataAction, name="UploadDataAction"),
    path('ViewData', views.ViewData, name="ViewData"),

    # 🔄 REQUEST FLOW
    path('RequestData', views.RequestData, name='RequestData'),
    path('RequestDataAction', views.RequestDataAction, name='RequestDataAction'),
    path('ViewRequests', views.ViewRequests, name='ViewRequests'),
    path('ApproveRequest', views.ApproveRequest, name='ApproveRequest'),
    path('RejectRequest', views.RejectRequest, name='RejectRequest'),

    # 🔐 ACCESS + DOWNLOAD
    path('AccessData', views.AccessData, name="AccessData"),
    path('DownloadFileAction', views.DownloadFileAction, name="DownloadFileAction"),

    # 📊 GRAPH
    path('Graph', views.Graph, name="Graph"),
]