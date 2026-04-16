class InvalidUserException(Exception):
    "Raised when the user is not in the database"
    def __str__(self):
        return "User does not exist"

class InvalidPostException(Exception):
    "Raised when the post content is empty or exceeds the maximum length"
    def __str__(self):
        return "Post content is invalid"

class InvalidCommentContentException(Exception):
    "Raised when the comment content is empty or exceeds the maximum length"
    def __str__(self):
        return "Comment content is invalid"

class InvalidReactionTypeException(Exception):
    "Raised when the reaction type is invalid"
    def __str__(self):
        return "Reaction type is invalid"


class UserCannotDeletePostException(Exception):
    "Raised when a user tries to delete a post that they did not create"
    def __str__(self):
        return "User cannot delete this post"