from django.db.models import Count
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny , IsAuthenticated
from rest_framework.viewsets import ViewSet
from rest_framework.response import Response
from rest_framework.request import Request
from django.shortcuts import get_object_or_404
from rest_framework.status import HTTP_200_OK , HTTP_404_NOT_FOUND , HTTP_201_CREATED , HTTP_403_FORBIDDEN, HTTP_204_NO_CONTENT
from rest_framework.pagination import PageNumberPagination
from apps.blog.models import Category, Tag , Post, Comment
from apps.blog.serializers import CategorySerializer, TagSerializer ,  PostReadSerializer, PostCreateSerializer, CommentReadSerializer, CommentCreateSerializer
from django.core.cache import cache
from apps.blog.tasks import send_new_comment_email

CATEGORY_CACHE_KEY= "blog_categories"
TAG_CACHE_KEY = "blog_tags"
CACHE_TIMEOUT= 600

class CategoryViewSet(ViewSet):
    """
    ViewSet for listing categories.
    """
    permission_classes=(AllowAny,)

    def list(self, request:Request) -> Response:
        """
        Return categories ordered by name
        """
        cached_categories=cache.get(CATEGORY_CACHE_KEY)

        if cached_categories is not None: 
            return Response(cached_categories, status=HTTP_200_OK)
        
        categories= Category.objects.order_by("name")
        serializer=CategorySerializer(categories, many=True)
        cache.set(
            CATEGORY_CACHE_KEY, 
            serializer.data, 
            timeout=CACHE_TIMEOUT, 
        )
        return Response(serializer.data, status=HTTP_200_OK)

class TagViewSet(ViewSet):

    permission_classes=(AllowAny,)
    
    def list(self, request:Request) -> Response:
        """
        Return tags ordered by name
        """
        cached_tags = cache.get(TAG_CACHE_KEY)
        if cached_tags is not None: 
            return Response(cached_tags, status=HTTP_200_OK)
        tags = Tag.objects.order_by("name")
        serializer = TagSerializer(tags, many=True)

        cache.set(
            TAG_CACHE_KEY, 
            serializer.data, 
            timeout=CACHE_TIMEOUT
        )

        return Response(serializer.data, status=HTTP_200_OK)


class PostViewSet(ViewSet):
    """
    ViewSet for retrieving published posts. 
    """
    permission_classes = (AllowAny,)

    def list(self, request: Request) -> Response:
        """
        Return published posts with pagination. 
        """

        posts = (
            Post.objects
            .filter(status="published")
            .select_related("author", "category")
            .prefetch_related("tags")
            .annotate(comments_count=Count("comments"))
            .order_by("-created_at")
        )
    
        category_slug = request.query_params.get("category")

        if category_slug: 
            posts = posts.filter(category__slug=category_slug)

        paginator = PageNumberPagination()
        paginator.page_size=10
        page = paginator.paginate_queryset(posts, request)

        serializer = PostReadSerializer(page, many=True)

        return paginator.get_paginated_response(serializer.data)

    def retrieve(self, request: Request, pk : str= None) -> Response :
        """
        Retrieve a published post or the author's own draft. 
        """

        post = get_object_or_404(
            Post.objects.select_related(
                "author", 
                "category",
            ).prefetch_related("tags"), 
            pk=pk,
        )
        if post.status != "published" and post.author_id != request.user.id:
            return Response(status=HTTP_404_NOT_FOUND)

        post = Post.objects.filter(pk=post.pk).annotate(
            comments_count= Count("comments")
        ).first()

        serializer = PostReadSerializer(post)

        return Response(serializer.data , status=HTTP_200_OK)

    def create(self, request: Request) -> Response: 
        """
        Create a post the authenticated user.
        """

        serializer = PostCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        post = serializer.save(author = request.user)

        response_serializer = PostReadSerializer(instance=post)

        return Response (
            response_serializer.data, 
            status = HTTP_201_CREATED ,
        )
    def get_permissions(self) : 
        """
        Set permissions for each action. 
        """

        if (self.action in (
            "create", 
            "partial_update", 
            "destroy", 
        ) 
        or (
            self.action == "comments"
            and self.request.method == "POST"
        )
        ): 
            return [IsAuthenticated()]

        return [AllowAny()]

    def partial_update(self, request: Request, pk: str = None) -> Response: 
        """
        Update a post owned by the authenticated user.
        """
        post = get_object_or_404(Post, pk=pk)

        if post.author_id != request.user.id: 
            return Response(status=HTTP_403_FORBIDDEN)

        serializer = PostCreateSerializer(
            instance= post, 
            data = request.data, 
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        post = serializer.save()

        post = (
            Post.objects
            .filter(pk=post.pk)
            .select_related("author", "category")
            .prefetch_related("tags")
            .annotate(comments_count=Count("comments"))
            .first()
        )

        response_serializer = PostReadSerializer(instance = post)

        return Response(
            response_serializer.data, 
            status=HTTP_200_OK,
        )

    def destroy(self, request: Request ,pk : str=None) -> Response: 
        """
        Delete a post owned by the user or by staff. 
        """    
        post = get_object_or_404(Post, pk=pk)

        if ( 
            post.author_id != request.user.id
            and not request.user.is_staff
        ): 
            return Response(status=HTTP_403_FORBIDDEN)

        post.delete()

        return Response(status=HTTP_204_NO_CONTENT)
    @action(
        detail=True, 
        methods=("GET", "POST"), 
        url_path="comments", 
    )
    def comments(self, request: Request, pk : str = None) -> Response : 
        """
        Retrieve or create comments for a published post.
        """
        post = get_object_or_404(
            Post, 
            pk=pk, 
            status= Post.Status.PUBLISHED
        )

        if request.method == "GET" :
            comments = (
                Comment.objects
                .filter(post=post)
                .select_related("author")
                .order_by("created_at")
            )

            serializer = CommentReadSerializer(
                comments, 
                many=True
            )

            return Response(
                serializer.data, 
                status=HTTP_200_OK, 
            )
        serializer = CommentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        comment = serializer.save(
            post=post, 
            author=request.user, 
        )
        send_new_comment_email.delay(comment.id)

        

        return Response(
            CommentReadSerializer(comment).data,
            status=HTTP_201_CREATED, 
        )