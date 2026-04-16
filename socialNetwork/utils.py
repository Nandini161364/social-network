from django.utils import timezone
import uuid
from django.db.models import Count, Q, F

from .exceptions import InvalidCommentContentException, InvalidPostException, InvalidReactionTypeException, InvalidUserException, UserCannotDeletePostException
from .models import Comment, Post, Reaction, User
from .constants import reaction_types, positive_reactions, negative_reactions


def create_post(user_id, post_content):
    try:
        if not User.objects.filter(user_id=user_id).exists():
            raise InvalidUserException
        elif not post_content or len(post_content) > 1000:
            raise InvalidPostException
        else:
            post = Post.objects.create(
                post_id=str(uuid.uuid4()),
                content=post_content,
                posted_by_id=user_id,
                posted_at=timezone.now(),
            )
            return post.post_id
    except (InvalidUserException, InvalidPostException) as error:
        print(error)

def create_comment(user_id, post_id, comment_content):
    try:
        if not User.objects.filter(user_id=user_id).exists():
            raise InvalidUserException
        if not Post.objects.filter(post_id=post_id).exists():
            raise InvalidPostException
        if not comment_content:
            raise InvalidCommentContentException
        else:
            comment = Comment.objects.create(
                comment_id=str(uuid.uuid4()),
                content=comment_content,
                commented_by_id=user_id,
                post_id=post_id,
                commented_at=timezone.now(),
            )
            return comment.comment_id
        
    except (InvalidUserException, InvalidPostException, InvalidCommentContentException) as error:
        print(error)


def reply_to_comment(user_id, comment_id, reply_content):
    try:
        if not User.objects.filter(user_id=user_id).exists():
            raise InvalidUserException
        if not Comment.objects.filter(comment_id=comment_id).exists():
            raise InvalidCommentContentException
        if not reply_content:
            raise InvalidCommentContentException
        else:
            reply_comment = Comment.objects.create(
                comment_id=str(uuid.uuid4()),
                content=reply_content,
                commented_by_id=user_id,
                parent_comment_id=comment_id,
                commented_at=timezone.now(),
            )
            return reply_comment.comment_id
        
    except (InvalidUserException, InvalidCommentContentException) as error:
        print(error)



def react_to_post(user_id, post_id, reaction_type):
    try:
        if not User.objects.filter(user_id=user_id).exists():
            raise InvalidUserException
        if not Post.objects.filter(post_id=post_id).exists():
            raise InvalidPostException
        if reaction_type not in reaction_types:
            raise InvalidReactionTypeException
    
        if Reaction.objects.filter(post_id=post_id, reacted_by_id=user_id).exists():
            existing_reaction = Reaction.objects.get(post_id=post_id, reacted_by_id=user_id)
            if existing_reaction.reaction == reaction_type:
                existing_reaction.delete()
            else:
                existing_reaction.reaction = reaction_type
                existing_reaction.reacted_at = timezone.now()
                existing_reaction.save()
        
        else:
            reaction = Reaction.objects.create(
                post_id=post_id,
                reaction=reaction_type,
                reacted_by_id=user_id,
                reacted_at=timezone.now(),
            )
    except (InvalidUserException, InvalidPostException, InvalidReactionTypeException) as error:
        print(error)
   

def react_to_comment(user_id, comment_id, reaction_type):
    try:
        if not User.objects.filter(user_id=user_id).exists():
            raise InvalidUserException
        if not comment_id:
            raise InvalidCommentContentException
        if reaction_type not in reaction_types:
            raise InvalidReactionTypeException
        if Reaction.objects.filter(comment_id=comment_id, reacted_by_id=user_id).exists():
            existing_reaction = Reaction.objects.get(comment_id=comment_id, reacted_by_id=user_id)
            if existing_reaction.reaction == reaction_type:
                existing_reaction.delete()
            else:
                existing_reaction.reaction = reaction_type
                existing_reaction.reacted_at = timezone.now()
                existing_reaction.save()
        else:
            reaction = Reaction.objects.create(
                comment_id=comment_id,
                reaction=reaction_type,
                reacted_by_id=user_id,
                reacted_at=timezone.now(),
            )
    except (InvalidUserException, InvalidCommentContentException, InvalidReactionTypeException) as error:
        print(error)
    
def get_total_reaction_count():
    result = Reaction.objects.aggregate(count=Count('id'))

    return {'count': result['count']}
    """
    :returns: {'count': 10}
    """


def get_reaction_metrics(post_id):
    if not Post.objects.filter(post_id=post_id).exists():
        raise InvalidPostException
    
    result = Reaction.objects.filter(post_id=post_id).values('reaction').annotate(count=Count('id'))
    reaction_count = {item['reaction']: item['count'] for item in result}

    return reaction_count
    """
    :returns: {'LIKE':4, 'WOW':2}
    """

def delete_post(user_id, post_id):
    try:
        if not User.objects.filter(user_id=user_id).exists():
            raise InvalidUserException
        if not Post.objects.filter(post_id=post_id).exists():
            raise InvalidPostException
        if not Post.objects.filter(post_id=post_id, posted_by_id=user_id).exists():
            raise UserCannotDeletePostException
    except (InvalidUserException, InvalidPostException, UserCannotDeletePostException) as error:
        print(error)
        return
    
    post = Post.objects.get(post_id=post_id)
    post.delete()


def get_posts_with_more_positive_reactions():
    result = Post.objects.annotate(
        positive_count=Count('reactions', filter=Q(reactions__reaction__in=positive_reactions)),
        negative_count=Count('reactions', filter=Q(reactions__reaction__in=negative_reactions))
    ).filter(positive_count__gt=F('negative_count'))
    post_ids = result.values_list('post_id', flat=True)

    return list(post_ids)


def get_posts_reacted_by_user(user_id):
    if not User.objects.filter(user_id=user_id).exists():
        raise InvalidUserException
    
    reactions = Reaction.objects.filter(reacted_by_id=user_id, post_id__isnull=False)
    post_ids = reactions.values_list('post_id', flat=True).distinct()
    return list(post_ids)

def get_reactions_to_post(post_id):
    if not Post.objects.filter(post_id=post_id).exists():
        raise InvalidPostException
    
    reactions = Reaction.objects.filter(post_id=post_id).select_related('reacted_by')
    return [
        {
            'user_id': r.reacted_by.user_id,
            'name': r.reacted_by.name,
            'profile_pic': r.reacted_by.profile_pic,
            'reaction': r.reaction
        }
        for r in reactions
    ]
    """
    :returns: [
        {"user_id": 1, "name": "iB Cricket", "profile_pic": "", "reaction": "LIKE"},
        ...
    ]
    """