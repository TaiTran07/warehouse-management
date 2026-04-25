from django.contrib.auth.views import LogoutView, PasswordChangeDoneView, PasswordChangeView, PasswordResetCompleteView, PasswordResetConfirmView, PasswordResetDoneView, PasswordResetView
from django.urls import path

from .views import CustomLoginView, ProfileView, RegisterView, ToggleApprovalView, UserListView, UserUpdateView

app_name = 'accounts'

urlpatterns = [
    path('dang-nhap/', CustomLoginView.as_view(), name='login'),
    path('dang-xuat/', LogoutView.as_view(), name='logout'),
    path('dang-ky/', RegisterView.as_view(), name='register'),
    path('ho-so/', ProfileView.as_view(), name='profile'),
    path('doi-mat-khau/', PasswordChangeView.as_view(template_name='registration/password_change_form.html', success_url='/tai-khoan/doi-mat-khau/xong/'), name='password_change'),
    path('doi-mat-khau/xong/', PasswordChangeDoneView.as_view(template_name='registration/password_change_done.html'), name='password_change_done'),
    path('quen-mat-khau/', PasswordResetView.as_view(template_name='registration/password_reset_form.html', email_template_name='registration/password_reset_email.txt', success_url='/tai-khoan/quen-mat-khau/xong/'), name='password_reset'),
    path('quen-mat-khau/xong/', PasswordResetDoneView.as_view(template_name='registration/password_reset_done.html'), name='password_reset_done'),
    path('dat-lai-mat-khau/<uidb64>/<token>/', PasswordResetConfirmView.as_view(template_name='registration/password_reset_confirm.html', success_url='/tai-khoan/dat-lai-mat-khau/xong/'), name='password_reset_confirm'),
    path('dat-lai-mat-khau/xong/', PasswordResetCompleteView.as_view(template_name='registration/password_reset_complete.html'), name='password_reset_complete'),
    path('nguoi-dung/', UserListView.as_view(), name='user_list'),
    path('nguoi-dung/<int:pk>/sua/', UserUpdateView.as_view(), name='user_update'),
    path('nguoi-dung/<int:pk>/duyet/', ToggleApprovalView.as_view(), name='user_toggle_approval'),
]
