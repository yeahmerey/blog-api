from rest_framework.routers import DefaultRouter
from apps.auths.views import UserViewSet, UserTokenRefreshView
from django.urls import path
router = DefaultRouter(trailing_slash=False)

router.register(
    prefix="users", 
    viewset=UserViewSet, 
    basename="users", 
)

urlpatterns = router.urls + [
    path(
        "token/refresh", 
        UserTokenRefreshView.as_view(), 
        name="token-refresh", 
    )
]