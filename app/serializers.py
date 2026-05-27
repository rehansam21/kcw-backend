from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import (
    Child, Subscription, SpeechCard, Story, 
    ScheduleTask, Reward, ProgressEntry, StarBalance, RewardRedemption
)

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'email', 'username', 'is_subscribed', 'subscription_plan', 'subscription_expiry']
        read_only_fields = ['is_subscribed', 'subscription_plan', 'subscription_expiry']


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password2 = serializers.CharField(write_only=True, min_length=8)
    
    class Meta:
        model = User
        fields = ['email', 'username', 'password', 'password2']
    
    def validate(self, data):
        if data['password'] != data['password2']:
            raise serializers.ValidationError("Passwords don't match")
        return data
    
    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(
            email=validated_data['email'],
            username=validated_data['username'],
            password=validated_data['password']
        )
        return user


class ChildSerializer(serializers.ModelSerializer):
    class Meta:
        model = Child
        fields = ['id', 'name', 'age', 'diagnosis', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class SubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subscription
        fields = [
            'id', 'plan', 'status', 'start_date', 'expiry_date', 
            'is_manual', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class SpeechCardSerializer(serializers.ModelSerializer):
    class Meta:
        model = SpeechCard
        fields = ['id', 'category', 'word', 'image_url', 'audio_url', 'created_at']


class StorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Story
        fields = ['id', 'title', 'pages', 'published', 'created_at']


class ScheduleTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScheduleTask
        fields = ['id', 'child', 'name', 'time', 'order', 'completed', 'created_at']
        read_only_fields = ['created_at']


class RewardSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reward
        fields = ['id', 'title', 'stars_required', 'image_url', 'active', 'created_at']


class ProgressEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = ProgressEntry
        fields = [
            'id', 'child', 'module', 'activity_id', 'success', 
            'stars_earned', 'notes', 'timestamp'
        ]
        read_only_fields = ['timestamp']


class StarBalanceSerializer(serializers.ModelSerializer):
    child_name = serializers.CharField(source='child.name', read_only=True)
    
    class Meta:
        model = StarBalance
        fields = ['id', 'child', 'child_name', 'total_stars', 'available_stars', 'updated_at']
        read_only_fields = ['updated_at']


class RewardRedemptionSerializer(serializers.ModelSerializer):
    reward_title = serializers.CharField(source='reward.title', read_only=True)
    child_name = serializers.CharField(source='child.name', read_only=True)
    
    class Meta:
        model = RewardRedemption
        fields = ['id', 'child', 'child_name', 'reward', 'reward_title', 'stars_spent', 'redeemed_at']
        read_only_fields = ['redeemed_at']


class CheckoutSessionSerializer(serializers.Serializer):
    plan = serializers.ChoiceField(choices=['monthly', 'yearly'])
    success_url = serializers.URLField()
    cancel_url = serializers.URLField()


class ManualSubscriptionSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    plan = serializers.ChoiceField(choices=['monthly', 'yearly'])
    duration_months = serializers.IntegerField(min_value=1, max_value=24)



"""
Action Identification Activity Serializers
Add these to your existing serializers.py file
"""

from rest_framework import serializers
from .models import (
    ActionImage,
    ActionActivitySession,
    ActionAttempt,
    ChildActionProfile
)


"""
Updated ActionImageSerializer with Image Upload Support
Replace your existing ActionImageSerializer with this version
"""

from rest_framework import serializers
from .models import ActionImage


class ActionImageSerializer(serializers.ModelSerializer):
    """Serializer for action images with upload support"""
    
    # Use the get_image_url() method to return the correct URL
    image_url = serializers.SerializerMethodField()
    all_correct_answers = serializers.SerializerMethodField()
    image_source = serializers.CharField(read_only=True)
    
    class Meta:
        model = ActionImage
        fields = [
            'id',
            'action_name',
            'category',
            'difficulty',
            'image_url',  # This will return either file URL or external URL
            'image_source',  # 'file' or 'url'
            'alternative_names',
            'all_correct_answers',
            'focus_areas',
            'description',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'image_source']
    
    def get_image_url(self, obj):
        """Get the appropriate image URL"""
        request = self.context.get('request')
        image_url = obj.get_image_url()
    
        # If it's a file upload, build absolute URL
        if obj.image_file and request:
            return request.build_absolute_uri(image_url)
    
        # For external URLs, return as-is
        return image_url

    # In app/serializers.py - ActionImageSerializer class

    def get_all_correct_answers(self, obj):
        """Get all acceptable answer variations"""
        # Start with action name
        answers = [obj.action_name.lower()]
        
        # Safely handle alternative_names
        if hasattr(obj, 'alternative_names') and obj.alternative_names:
            if isinstance(obj.alternative_names, list):
                for alt in obj.alternative_names:
                    if isinstance(alt, str):
                        answers.append(alt.lower())
                    elif isinstance(alt, dict):
                        # Handle dict format
                        for key in ['name', 'value', 'answer', 'text']:
                            if key in alt:
                                answers.append(str(alt[key]).lower())
                                break
    
        return answers
    
    def validate(self, data):
        """
        Validate that at least one image source is provided
        """
        # Check if this is an update or create
        if self.instance:
            # Update - check if either field is being updated or already exists
            image_file = data.get('image_file', self.instance.image_file)
            image_url = data.get('image_url', self.instance.image_url)
        else:
            # Create - check if at least one is provided
            image_file = data.get('image_file')
            image_url = data.get('image_url')
        
        if not image_file and not image_url:
            raise serializers.ValidationError(
                'You must provide either an image_url or upload an image_file.'
            )
        
        return data

class ActionAttemptSerializer(serializers.ModelSerializer):
    """Serializer for individual attempts"""
    
    action_name = serializers.CharField(source='action_image.action_name', read_only=True)
    action_image_url = serializers.URLField(source='action_image.image_url', read_only=True)
    
    class Meta:
        model = ActionAttempt
        fields = [
            'id',
            'session',
            'action_image',
            'action_name',
            'action_image_url',
            'child_response',
            'is_correct',
            'response_time_seconds',
            'input_method_used',
            'confidence_score',
            'needs_review',
            'timestamp'
        ]
        read_only_fields = ['id', 'timestamp']


class ActionActivitySessionSerializer(serializers.ModelSerializer):
    """Serializer for action identification sessions"""
    
    child_name = serializers.CharField(source='child.name', read_only=True)
    accuracy_rate = serializers.FloatField(read_only=True)
    duration_minutes = serializers.FloatField(read_only=True)
    is_complete = serializers.BooleanField(read_only=True)
    attempts = ActionAttemptSerializer(many=True, read_only=True)
    
    class Meta:
        model = ActionActivitySession
        fields = [
            'id',
            'child',
            'child_name',
            'started_at',
            'completed_at',
            'difficulty_level',
            'preferred_input_mode',
            'total_attempts',
            'correct_answers',
            'stars_earned',
            'accuracy_rate',
            'duration_minutes',
            'is_complete',
            'notes',
            'attempts'
        ]
        read_only_fields = [
            'id',
            'started_at',
            'child_name',
            'accuracy_rate',
            'duration_minutes',
            'is_complete'
        ]


class ActionActivitySessionCreateSerializer(serializers.ModelSerializer):
    """Simplified serializer for creating sessions"""
    
    class Meta:
        model = ActionActivitySession
        fields = [
            'child',
            'difficulty_level',
            'preferred_input_mode'
        ]


class ChildActionProfileSerializer(serializers.ModelSerializer):
    """Serializer for child's adaptive learning profile"""
    
    child_name = serializers.CharField(source='child.name', read_only=True)
    overall_accuracy = serializers.FloatField(read_only=True)
    mastered_count = serializers.IntegerField(read_only=True)
    struggling_count = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = ChildActionProfile
        fields = [
            'id',
            'child',
            'child_name',
            'current_difficulty_level',
            'mastered_actions',
            'mastered_count',
            'struggling_actions',
            'struggling_count',
            'preferred_input_mode',
            'total_sessions',
            'total_correct',
            'total_attempts',
            'overall_accuracy',
            'average_session_duration',
            'longest_streak',
            'current_streak',
            'last_activity',
            'created_at',
            'updated_at'
        ]
        read_only_fields = [
            'id',
            'child_name',
            'overall_accuracy',
            'mastered_count',
            'struggling_count',
            'created_at',
            'updated_at'
        ]


class ActionAttemptCreateSerializer(serializers.Serializer):
    """Serializer for creating/submitting action attempts"""
    
    session_id = serializers.IntegerField()
    action_image_id = serializers.IntegerField()
    child_response = serializers.CharField(max_length=200)
    input_method = serializers.ChoiceField(
        choices=['touch', 'voice', 'caregiver'],
        default='touch'
    )
    response_time_seconds = serializers.FloatField(required=False, allow_null=True)
    
    def validate_session_id(self, value):
        """Validate that session exists and belongs to user"""
        try:
            session = ActionActivitySession.objects.get(id=value)
            if session.completed_at:
                raise serializers.ValidationError("Session is already completed")
            return value
        except ActionActivitySession.DoesNotExist:
            raise serializers.ValidationError("Invalid session ID")
    
    def validate_action_image_id(self, value):
        """Validate that action image exists"""
        try:
            ActionImage.objects.get(id=value, is_active=True)
            return value
        except ActionImage.DoesNotExist:
            raise serializers.ValidationError("Invalid action image ID")


class ActionSessionCompleteSerializer(serializers.Serializer):
    """Serializer for completing sessions"""
    
    session_id = serializers.IntegerField()
    
    def validate_session_id(self, value):
        """Validate that session exists and isn't already completed"""
        try:
            session = ActionActivitySession.objects.get(id=value)
            if session.completed_at:
                raise serializers.ValidationError("Session is already completed")
            return value
        except ActionActivitySession.DoesNotExist:
            raise serializers.ValidationError("Invalid session ID")