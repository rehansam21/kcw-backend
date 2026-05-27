from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class User(AbstractUser):
    """Custom User model with subscription fields"""
    email = models.EmailField(unique=True)
    is_subscribed = models.BooleanField(default=False)
    subscription_plan = models.CharField(
        max_length=20,
        choices=[('monthly', 'Monthly'), ('yearly', 'Yearly')],
        blank=True,
        null=True
    )
    subscription_expiry = models.DateField(blank=True, null=True)
    
    # Fix for groups and user_permissions clash
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name='custom_user_set',
        related_query_name='custom_user',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='custom_user_set',
        related_query_name='custom_user',
    )
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    def __str__(self):
        return self.email
    
    @property
    def subscription_active(self):
        """Check if subscription is currently active"""
        if not self.is_subscribed or not self.subscription_expiry:
            return False
        return self.subscription_expiry >= timezone.now().date()


class Child(models.Model):
    """Child profile linked to parent user"""
    DIAGNOSIS_CHOICES = [
        ('speech', 'Speech Delay'),
        ('autism', 'Autism'),
        ('adhd', 'ADHD'),
        ('cp', 'Cerebral Palsy'),
        ('multiple', 'Multiple'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='children')
    name = models.CharField(max_length=100)
    age = models.IntegerField()
    diagnosis = models.CharField(max_length=20, choices=DIAGNOSIS_CHOICES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.user.email})"


class Subscription(models.Model):
    """Stripe subscription tracking"""
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('canceled', 'Canceled'),
        ('incomplete', 'Incomplete'),
        ('past_due', 'Past Due'),
    ]
    
    PLAN_CHOICES = [
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='subscription_detail')
    stripe_customer_id = models.CharField(max_length=255, blank=True, null=True)
    stripe_subscription_id = models.CharField(max_length=255, blank=True, null=True)
    plan = models.CharField(max_length=20, choices=PLAN_CHOICES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='inactive')
    start_date = models.DateTimeField(blank=True, null=True)
    expiry_date = models.DateTimeField(blank=True, null=True)
    is_manual = models.BooleanField(default=False)  # For cash/offline payments
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.email} - {self.plan} ({self.status})"


class SpeechCard(models.Model):
    """Flashcards for speech therapy"""
    CATEGORY_CHOICES = [
        ('animals', 'Animals'),
        ('colors', 'Colors'),
        ('fruits', 'Fruits'),
        ('vehicles', 'Vehicles'),
        ('actions', 'Actions'),
        ('emotions', 'Emotions'),
    ]
    
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    word = models.CharField(max_length=100)
    image_url = models.URLField()
    audio_url = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['category', 'word']
    
    def __str__(self):
        return f"{self.category} - {self.word}"


class Story(models.Model):
    """Stories for reading comprehension"""
    title = models.CharField(max_length=200)
    pages = models.JSONField(default=list)  # List of {text, image_url}
    published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = 'Stories'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class ScheduleTask(models.Model):
    """Daily schedule tasks for autism module"""
    child = models.ForeignKey(Child, on_delete=models.CASCADE, related_name='schedule_tasks')
    name = models.CharField(max_length=200)
    time = models.TimeField(blank=True, null=True)
    order = models.IntegerField(default=0)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['order', 'time']
    
    def __str__(self):
        return f"{self.child.name} - {self.name}"


class Reward(models.Model):
    """Redeemable rewards system"""
    title = models.CharField(max_length=200)
    stars_required = models.IntegerField()
    image_url = models.URLField(blank=True, null=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['stars_required']
    
    def __str__(self):
        return f"{self.title} ({self.stars_required} stars)"


class ProgressEntry(models.Model):
    """Progress tracking for all activities"""
    MODULE_CHOICES = [
        ('speech', 'Speech'),
        ('autism', 'Autism'),
        ('adhd', 'ADHD'),
        ('cp', 'CP'),
    ]
    
    child = models.ForeignKey(Child, on_delete=models.CASCADE, related_name='progress_entries')
    module = models.CharField(max_length=20, choices=MODULE_CHOICES)
    activity_id = models.CharField(max_length=100)  # e.g., "flashcard-23", "focus-timer"
    success = models.BooleanField(default=True)
    stars_earned = models.IntegerField(default=0)
    notes = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = 'Progress Entries'
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.child.name} - {self.module} - {self.activity_id}"


class StarBalance(models.Model):
    """Track star balance for each child"""
    child = models.OneToOneField(Child, on_delete=models.CASCADE, related_name='star_balance')
    total_stars = models.IntegerField(default=0)
    available_stars = models.IntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.child.name} - {self.available_stars} stars"


class RewardRedemption(models.Model):
    """Track reward redemptions"""
    child = models.ForeignKey(Child, on_delete=models.CASCADE, related_name='redemptions')
    reward = models.ForeignKey(Reward, on_delete=models.CASCADE)
    stars_spent = models.IntegerField()
    redeemed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-redeemed_at']
    
    def __str__(self):
        return f"{self.child.name} - {self.reward.title}"





"""
Action Identification Activity Models
Add these to your existing models.py file
"""

from django.db import models
from django.utils import timezone
import random


"""
Updated ActionImage Model with Image Upload Support
Replace your existing ActionImage model with this version
"""

from django.db import models
from django.core.validators import URLValidator
from django.core.exceptions import ValidationError
import os


class ActionImage(models.Model):
    """
    Repository of action images for the identification activity
    Supports both URL and direct file upload
    """
    
    # Define choices FIRST, before using them in fields
    ACTION_CATEGORIES = [
        ('basic', 'Basic Actions'),      # eating, drinking, sleeping
        ('movement', 'Movement'),        # running, jumping, walking
        ('daily', 'Daily Living'),       # brushing, washing, dressing
        ('social', 'Social'),            # waving, hugging, playing
        ('emotions', 'Emotional'),       # crying, laughing, thinking
    ]
    
    DIFFICULTY_LEVELS = [
        (1, 'Level 1 - Very Simple'),   # Single clear action, no distractions
        (2, 'Level 2 - Simple'),        # Clear action with minimal context
        (3, 'Level 3 - Moderate'),      # Action with environmental context
        (4, 'Level 4 - Complex'),       # Abstract or subtle actions
    ]
    
    # NOW you can use them in fields
    action_name = models.CharField(
        max_length=100, 
        help_text="Primary action verb (e.g., 'eating')"
    )
    category = models.CharField(max_length=20, choices=ACTION_CATEGORIES)
    difficulty = models.IntegerField(choices=DIFFICULTY_LEVELS, default=1)
    
    # Image options
    image_url = models.URLField(
        blank=True,
        null=True,
        help_text="URL to external image (e.g., from Unsplash, Cloudinary)"
    )
    image_file = models.ImageField(
        upload_to='action_images/%Y/%m/',
        blank=True,
        null=True,
        help_text="Or upload an image file directly"
    )
    
    # Alternative acceptable answers for the same action
    alternative_names = models.JSONField(
        default=list, 
        help_text="List of alternative names: ['having food', 'consuming']"
    )
    
    # Visual cues for highlighting (future enhancement)
    focus_areas = models.JSONField(
        default=dict,
        blank=True,
        help_text="Coordinates for highlighting: {x, y, width, height}"
    )
    
    # Metadata
    description = models.TextField(
        blank=True, 
        help_text="Description for caregivers"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['difficulty', 'action_name']
        indexes = [
            models.Index(fields=['difficulty', 'category', 'is_active']),
        ]
    
    def __str__(self):
        return f"{self.action_name} (Level {self.difficulty})"
    
    def clean(self):
        """Validate that at least one image source is provided"""
        from django.core.exceptions import ValidationError
        if not self.image_url and not self.image_file:
            raise ValidationError(
                'You must provide either an image URL or upload an image file.'
            )
    
    def save(self, *args, **kwargs):
        """Run validation before saving"""
        self.full_clean()
        super().save(*args, **kwargs)
    
    def get_image_url(self):
        """
        Get the image URL (prioritizes uploaded file over external URL)
        Returns the URL that should be used in the frontend
        """
        if self.image_file:
            return self.image_file.url
        return self.image_url or ''
    
    @property
    def image_source(self):
        """Returns 'file' or 'url' to indicate which source is being used"""
        if self.image_file:
            return 'file'
        elif self.image_url:
            return 'url'
        return 'none'
    
    def get_all_correct_answers(self):
        """
        Return list of all acceptable answers
        Handles both string lists and dict lists for backwards compatibility
        """
        answers = [self.action_name.lower()]
        
        # Handle None or empty
        if not self.alternative_names:
            return answers
        
        # Handle list
        if isinstance(self.alternative_names, list):
            for alt in self.alternative_names:
                if isinstance(alt, str):
                    # Direct string - the normal case
                    answers.append(alt.lower())
                elif isinstance(alt, dict):
                    # Dictionary format - extract value
                    for key in ['name', 'value', 'answer', 'text']:
                        if key in alt:
                            answers.append(str(alt[key]).lower())
                            break
                    else:
                        # No known key, try first value
                        if alt:
                            first_value = list(alt.values())[0]
                            if first_value:
                                answers.append(str(first_value).lower())
        
        return answers
    
    def delete(self, *args, **kwargs):
        """Delete the image file when the model is deleted"""
        if self.image_file:
            storage = self.image_file.storage
            if storage.exists(self.image_file.name):
                storage.delete(self.image_file.name)
        super().delete(*args, **kwargs)

        
class ActionActivitySession(models.Model):
    """
    Tracks individual gameplay sessions for action identification
    """
    child = models.ForeignKey(
        'Child', 
        on_delete=models.CASCADE, 
        related_name='action_sessions'
    )
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    # Session configuration
    difficulty_level = models.IntegerField(default=1)
    preferred_input_mode = models.CharField(
        max_length=20,
        choices=[
            ('touch', 'Touch/Tap'),
            ('voice', 'Voice Input'),
            ('caregiver', 'Caregiver Assisted')
        ],
        default='touch'
    )
    
    # Performance metrics
    total_attempts = models.IntegerField(default=0)
    correct_answers = models.IntegerField(default=0)
    stars_earned = models.IntegerField(default=0)
    
    # Session notes
    notes = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-started_at']
        indexes = [
            models.Index(fields=['child', '-started_at']),
        ]
    
    def __str__(self):
        return f"{self.child.name} - {self.started_at.strftime('%Y-%m-%d %H:%M')}"
    
    @property
    def accuracy_rate(self):
        """Calculate accuracy percentage"""
        if self.total_attempts == 0:
            return 0
        return round((self.correct_answers / self.total_attempts) * 100, 2)
    
    @property
    def is_complete(self):
        """Check if session is completed"""
        return self.completed_at is not None
    
    @property
    def duration_minutes(self):
        """Calculate session duration in minutes"""
        if not self.completed_at:
            return None
        duration = (self.completed_at - self.started_at).total_seconds()
        return round(duration / 60, 2)


class ActionAttempt(models.Model):
    """
    Records each individual attempt within a session
    Tracks what the child answered and whether it was correct
    """
    session = models.ForeignKey(
        ActionActivitySession, 
        on_delete=models.CASCADE, 
        related_name='attempts'
    )
    action_image = models.ForeignKey(ActionImage, on_delete=models.CASCADE)
    
    # Response details
    child_response = models.CharField(
        max_length=200, 
        help_text="What the child said or selected"
    )
    is_correct = models.BooleanField()
    response_time_seconds = models.FloatField(
        null=True, 
        blank=True,
        help_text="Time taken to respond"
    )
    input_method_used = models.CharField(
        max_length=20,
        choices=[
            ('touch', 'Touch'),
            ('voice', 'Voice'),
            ('caregiver', 'Caregiver')
        ]
    )
    
    # AI analysis (for voice recognition)
    confidence_score = models.FloatField(
        null=True, 
        blank=True,
        help_text="Voice recognition confidence (0-1)"
    )
    needs_review = models.BooleanField(
        default=False,
        help_text="Flag for caregiver review"
    )
    
    # Timestamp
    timestamp = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['timestamp']
        indexes = [
            models.Index(fields=['session', 'timestamp']),
            models.Index(fields=['action_image', 'is_correct']),
        ]
    
    def __str__(self):
        status = "✓" if self.is_correct else "✗"
        return f"{status} {self.action_image.action_name} - '{self.child_response}'"


class ChildActionProfile(models.Model):
    """
    Adaptive learning profile for each child
    Tracks progress, preferences, and mastery
    """
    child = models.OneToOneField(
        'Child', 
        on_delete=models.CASCADE, 
        related_name='action_profile'
    )
    
    # Current difficulty tracking
    current_difficulty_level = models.IntegerField(
        default=1,
        help_text="Current adaptive difficulty level (1-4)"
    )
    
    # Mastered actions (list of action IDs the child consistently gets right)
    mastered_actions = models.JSONField(
        default=list,
        help_text="List of action image IDs that are mastered"
    )
    
    # Actions needing reinforcement (struggling with)
    struggling_actions = models.JSONField(
        default=list,
        help_text="List of action image IDs that need more practice"
    )
    
    # Preferred learning mode
    preferred_input_mode = models.CharField(
        max_length=20,
        choices=[
            ('touch', 'Touch/Tap'),
            ('voice', 'Voice Input'),
            ('caregiver', 'Caregiver Assisted')
        ],
        default='touch'
    )
    
    # Cumulative performance history
    total_sessions = models.IntegerField(default=0)
    total_correct = models.IntegerField(default=0)
    total_attempts = models.IntegerField(default=0)
    
    # Engagement metrics
    average_session_duration = models.FloatField(
        default=0,
        help_text="Average session duration in minutes"
    )
    longest_streak = models.IntegerField(
        default=0,
        help_text="Longest streak of consecutive correct answers"
    )
    current_streak = models.IntegerField(
        default=0,
        help_text="Current streak of consecutive correct answers"
    )
    
    # Timestamps
    last_activity = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        indexes = [
            models.Index(fields=['child', 'current_difficulty_level']),
        ]
    
    def __str__(self):
        return f"{self.child.name} - Level {self.current_difficulty_level}"
    
    @property
    def overall_accuracy(self):
        """Calculate overall accuracy percentage"""
        if self.total_attempts == 0:
            return 0
        return round((self.total_correct / self.total_attempts) * 100, 2)
    
    @property
    def mastered_count(self):
        """Count of mastered actions"""
        return len(self.mastered_actions or [])
    
    @property
    def struggling_count(self):
        """Count of actions needing practice"""
        return len(self.struggling_actions or [])
    
    def update_streak(self, is_correct):
        """Update current and longest streak"""
        if is_correct:
            self.current_streak += 1
            if self.current_streak > self.longest_streak:
                self.longest_streak = self.current_streak
        else:
            self.current_streak = 0
        self.save()
    
    def add_mastered_action(self, action_id):
        """Add action to mastered list"""
        mastered = self.mastered_actions or []
        if str(action_id) not in mastered:
            mastered.append(str(action_id))
            self.mastered_actions = mastered
            
            # Remove from struggling if present
            self.remove_struggling_action(action_id)
            self.save()
    
    def add_struggling_action(self, action_id):
        """Add action to struggling list"""
        struggling = self.struggling_actions or []
        if str(action_id) not in struggling:
            struggling.append(str(action_id))
            self.struggling_actions = struggling
            self.save()
    
    def remove_struggling_action(self, action_id):
        """Remove action from struggling list"""
        struggling = self.struggling_actions or []
        if str(action_id) in struggling:
            struggling.remove(str(action_id))
            self.struggling_actions = struggling
            self.save()