from rest_framework.serializers import ModelSerializer, IntegerField , PrimaryKeyRelatedField
from apps.blog.models import Category, Tag, Post, Comment
from apps.auths.models import CustomUser
from django.utils.text import slugify


class CategorySerializer(ModelSerializer):
    """
    Serializer for categories.
    """
    class Meta: 
        """Serializer metadata"""
        model=Category
        fields= ("id", "name", "slug")

class TagSerializer(ModelSerializer):
    """
    Serializer for tags.
    """

    class Meta: 
        """Serializer metadata"""
        model=Tag 
        fields=("id", "name", "slug")

class PostAuthorSerializer(ModelSerializer):
    """
    Serializer for post author information.
    """

    class Meta: 
        """Serializer metadata"""
        model = CustomUser
        fields = ("id", "email", "first_name", "last_name")

class PostReadSerializer(ModelSerializer):
    """
    Serializer for retrieving posts. 
    """

    author = PostAuthorSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    comments_count=IntegerField(read_only=True)

    class Meta: 
        """Serializer metadata."""

        model = Post
        fields = (
            "id", 
            "title", 
            "slug", 
            "body",
            "author", 
            "category", 
            "tags", 
            "comments_count", 
            "status", 
            "created_at", 
            "updated_at", 
        )

class PostCreateSerializer(ModelSerializer):
    """
    Serializer for creating posts.
    """

    tags = PrimaryKeyRelatedField(
        queryset = Tag.objects.all(), 
        many=True, 
        required=False, 
    )
    class Meta : 
        """Serializer metadata."""

        model = Post
        fields = (
            "title", 
            "body", 
            "category", 
            "tags", 
            "status", 
        )
    def create(self, validated_data) : 
        """
        Create a post with a unique slug. 
        """

        tags = validated_data.pop("tags", [])
        author = validated_data.pop("author")

        base_slug = slugify(validated_data["title"]) or "post"
        slug = base_slug
        counter = 2

        while Post.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1 

        post = Post.objects.create(
            author= author, 
            slug= slug, 
            **validated_data, 
        )
        post.tags.set(tags)

        return post

class CommentReadSerializer(ModelSerializer): 
    """
    Serializer for retrieving comments. 
    """

    author = PostAuthorSerializer(read_only=True)

    class Meta: 
        """Serializer metadata."""
        model = Comment
        fields = (
            "id", 
            "author", 
            "body", 
            "created_at"
        )
class CommentCreateSerializer(ModelSerializer): 
    """
    Serializer for creating comments. 
    """
    model = Comment 
    fields  = ("body", )