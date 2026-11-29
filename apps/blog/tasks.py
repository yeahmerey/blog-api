from celery import shared_task
from django.core.mail import send_mail 
from django.conf import settings

from apps.blog.models import Comment

@shared_task
def send_new_comment_email(comment_id):
    comment = Comment.objects.select_related(
        "post", 
        "post__author", 
        "author",
    ).get(id=comment_id)

    post_author = comment.post.author

    if not post_author or post_author == comment.author: 
        return 

    author_name = (
        f"{comment.author.first_name}"
        f"{comment.author.last__name}"
    ).strip()

    subject = f"New comment on {comment.post.title}"

    message = (
        f"{author_name} left a comment on your post:\n\n"
        f"{comment.body}"
    )

    send_mail(
        subject=subject, 
        message=message, 
        from_email = settings.DEFAULT_FROM_EMAIL,
        recipent_list=[post_author.email], 
        fail_silently=False
    )