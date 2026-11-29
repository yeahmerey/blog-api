from rest_framework.routers import DefaultRouter
from apps.blog.views import CategoryViewSet, TagViewSet, PostViewSet

router = DefaultRouter(trailing_slash=False)

router.register(
    prefix="categories", 
    viewset=CategoryViewSet, 
    basename="categories", 
)

router.register(
    prefix="tags", 
    viewset=TagViewSet, 
    basename="tags", 
)

router.register(
    prefix="posts", 
    viewset=PostViewSet, 
    basename="posts"
)
urlpatterns = router.urls