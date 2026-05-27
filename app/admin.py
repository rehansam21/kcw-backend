from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User, Child, Subscription, SpeechCard, Story,
    ScheduleTask, Reward, ProgressEntry, StarBalance, RewardRedemption
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'is_subscribed', 'subscription_plan', 'subscription_expiry', 'is_staff']
    list_filter = ['is_subscribed', 'subscription_plan', 'is_staff', 'is_active']
    search_fields = ['email', 'username']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Subscription Info', {
            'fields': ('is_subscribed', 'subscription_plan', 'subscription_expiry')
        }),
    )


@admin.register(Child)
class ChildAdmin(admin.ModelAdmin):
    list_display = ['name', 'age', 'diagnosis', 'user', 'created_at']
    list_filter = ['diagnosis', 'created_at']
    search_fields = ['name', 'user__email']
    date_hierarchy = 'created_at'


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ['user', 'plan', 'status', 'start_date', 'expiry_date', 'is_manual']
    list_filter = ['plan', 'status', 'is_manual']
    search_fields = ['user__email', 'stripe_customer_id', 'stripe_subscription_id']
    date_hierarchy = 'created_at'
    readonly_fields = ['stripe_customer_id', 'stripe_subscription_id', 'created_at', 'updated_at']


@admin.register(SpeechCard)
class SpeechCardAdmin(admin.ModelAdmin):
    list_display = ['word', 'category', 'image_url', 'audio_url', 'created_at']
    list_filter = ['category']
    search_fields = ['word', 'category']
    ordering = ['category', 'word']


@admin.register(Story)
class StoryAdmin(admin.ModelAdmin):
    list_display = ['title', 'published', 'created_at']
    list_filter = ['published', 'created_at']
    search_fields = ['title']
    date_hierarchy = 'created_at'


@admin.register(ScheduleTask)
class ScheduleTaskAdmin(admin.ModelAdmin):
    list_display = ['name', 'child', 'time', 'order', 'completed', 'created_at']
    list_filter = ['completed', 'created_at']
    search_fields = ['name', 'child__name']


@admin.register(Reward)
class RewardAdmin(admin.ModelAdmin):
    list_display = ['title', 'stars_required', 'active', 'created_at']
    list_filter = ['active', 'created_at']
    search_fields = ['title']
    ordering = ['stars_required']


@admin.register(ProgressEntry)
class ProgressEntryAdmin(admin.ModelAdmin):
    list_display = ['child', 'module', 'activity_id', 'success', 'stars_earned', 'timestamp']
    list_filter = ['module', 'success', 'timestamp']
    search_fields = ['child__name', 'activity_id']
    date_hierarchy = 'timestamp'
    readonly_fields = ['timestamp']


@admin.register(StarBalance)
class StarBalanceAdmin(admin.ModelAdmin):
    list_display = ['child', 'total_stars', 'available_stars', 'updated_at']
    search_fields = ['child__name']
    readonly_fields = ['updated_at']


@admin.register(RewardRedemption)
class RewardRedemptionAdmin(admin.ModelAdmin):
    list_display = ['child', 'reward', 'stars_spent', 'redeemed_at']
    list_filter = ['redeemed_at']
    search_fields = ['child__name', 'reward__title']
    date_hierarchy = 'redeemed_at'
    readonly_fields = ['redeemed_at']





"""
Django Admin Configuration for Action Identification Models
Add this to your app/admin.py file
"""

from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.db.models import Count, Avg, Sum
from .models import (
    ActionImage,
    ActionActivitySession,
    ActionAttempt,
    ChildActionProfile
)


# ============================================
# INLINE ADMINS
# ============================================

class ActionAttemptInline(admin.TabularInline):
    """Inline display of attempts within a session"""
    model = ActionAttempt
    extra = 0
    readonly_fields = ['timestamp', 'action_image', 'is_correct', 'confidence_score', 'response_time_seconds']
    fields = ['action_image', 'child_response', 'is_correct', 'input_method_used', 'response_time_seconds', 'confidence_score']
    can_delete = False
    
    def has_add_permission(self, request, obj=None):
        return False


# ============================================
# ACTION IMAGE ADMIN
# ============================================

"""
Updated Django Admin with Image Upload Support
Replace the ActionImageAdmin class in your admin.py
"""

from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe


from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Count, Avg, Q
from .models import ActionImage, ActionActivitySession, ActionAttempt, ChildActionProfile


from django.contrib import admin
from django.db.models import Count, Avg
from .models import ActionImage, ActionActivitySession, ActionAttempt, ChildActionProfile


@admin.register(ActionImage)
class ActionImageAdmin(admin.ModelAdmin):
    """Admin interface for managing action images with upload support"""
    
    list_display = [
        'action_name',
        'category',
        'difficulty',
        'image_source_display',
        'is_active',
        'created_at'
    ]
    
    list_filter = [
        'difficulty',
        'category',
        'is_active',
        'created_at'
    ]
    
    search_fields = [
        'action_name',
        'description'
    ]
    
    readonly_fields = [
        'created_at',
        'updated_at'
    ]
    
    fieldsets = (
        ('Basic Information', {
            'fields': (
                'action_name',
                'category',
                'difficulty',
                'description'
            )
        }),
        ('Image Source', {
            'fields': (
                'image_file',
                'image_url',
            ),
            'description': 'Choose ONE: Upload a file OR provide a URL'
        }),
        ('Alternative Answers', {
            'fields': (
                'alternative_names',
            ),
            'description': 'Enter as JSON list: ["answer1", "answer2"]'
        }),
        ('Visual Cues', {
            'fields': ('focus_areas',),
            'classes': ('collapse',),
        }),
        ('Status', {
            'fields': (
                'is_active',
                'created_at',
                'updated_at'
            )
        })
    )
    
    ordering = ['difficulty', 'action_name']
    list_per_page = 50
    
    def image_source_display(self, obj):
        """Display which image source is being used"""
        if obj.image_file:
            return '📁 File'
        elif obj.image_url:
            return '🔗 URL'
        return '❌ None'
    image_source_display.short_description = 'Source'


@admin.register(ActionActivitySession)
class ActionActivitySessionAdmin(admin.ModelAdmin):
    """Admin interface for action identification sessions"""
    
    list_display = [
        'id',
        'child',
        'started_at',
        'difficulty_level',
        'total_attempts',
        'correct_answers',
        'stars_earned',
        'is_complete'
    ]
    
    list_filter = [
        'started_at',
        'difficulty_level',
        'preferred_input_mode',
    ]
    
    search_fields = ['child__name']
    
    readonly_fields = [
        'started_at',
        'completed_at',
    ]
    
    fieldsets = (
        ('Session Info', {
            'fields': (
                'child',
                'started_at',
                'completed_at',
                'difficulty_level',
                'preferred_input_mode'
            )
        }),
        ('Performance', {
            'fields': (
                'total_attempts',
                'correct_answers',
                'stars_earned',
            )
        })
    )


@admin.register(ActionAttempt)
class ActionAttemptAdmin(admin.ModelAdmin):
    """Admin interface for individual action attempts"""
    
    list_display = [
        'id',
        'session',
        'action_image',
        'is_correct',
        'child_response',
        'input_method_used',
        'response_time_seconds',
        'timestamp'
    ]
    
    list_filter = [
        'is_correct',
        'input_method_used',
        'needs_review',
        'timestamp'
    ]
    
    search_fields = [
        'child_response',
        'action_image__action_name',
    ]
    
    readonly_fields = ['timestamp']


@admin.register(ChildActionProfile)
class ChildActionProfileAdmin(admin.ModelAdmin):
    """Admin interface for child action learning profiles"""
    
    list_display = [
        'child',
        'current_difficulty_level',
        'total_sessions',
        'total_attempts',
        'total_correct',
        'current_streak',
        'last_activity'
    ]
    
    list_filter = [
        'current_difficulty_level',
        'preferred_input_mode',
        'last_activity'
    ]
    
    search_fields = ['child__name']
    
    readonly_fields = [
        'created_at',
        'updated_at',
    ]
    
    fieldsets = (
        ('Child Info', {
            'fields': ('child', 'current_difficulty_level', 'preferred_input_mode')
        }),
        ('Statistics', {
            'fields': (
                'total_sessions',
                'total_attempts',
                'total_correct',
                'average_session_duration',
                'current_streak',
                'longest_streak',
                'mastered_actions',
                'struggling_actions'
            )
        }),
        ('Timestamps', {
            'fields': ('last_activity', 'created_at', 'updated_at'),
        })
    )
    
    # ============================================
# ACTION ACTIVITY SESSION ADMIN
# ============================================

# @admin.register(ActionActivitySession)
# class ActionActivitySessionAdmin(admin.ModelAdmin):
#     """Admin interface for viewing gameplay sessions"""
    
#     list_display = [
#         'id',
#         'child_link',
#         'started_at',
#         'duration_display',
#         'difficulty_level',
#         'attempts_display',
#         'accuracy_display',
#         'stars_earned',
#         'is_complete',
#         'preferred_input_mode'
#     ]
    
#     list_filter = [
#         'difficulty_level',
#         'preferred_input_mode',
#         'completed_at',
#         'started_at'
#     ]
    
#     search_fields = [
#         'child__name',
#         'child__user__email',
#         'notes'
#     ]
    
#     readonly_fields = [
#         'child',
#         'started_at',
#         'completed_at',
#         'difficulty_level',
#         'total_attempts',
#         'correct_answers',
#         'stars_earned',
#         'accuracy_rate',
#         'duration_minutes',
#         'performance_summary'
#     ]
    
#     fieldsets = (
#         ('Session Information', {
#             'fields': (
#                 'child',
#                 'started_at',
#                 'completed_at',
#                 'duration_minutes'
#             )
#         }),
#         ('Configuration', {
#             'fields': (
#                 'difficulty_level',
#                 'preferred_input_mode'
#             )
#         }),
#         ('Performance Metrics', {
#             'fields': (
#                 'total_attempts',
#                 'correct_answers',
#                 'accuracy_rate',
#                 'stars_earned',
#                 'performance_summary'
#             )
#         }),
#         ('Notes', {
#             'fields': ('notes',),
#             'classes': ('collapse',)
#         })
#     )
    
#     inlines = [ActionAttemptInline]
    
#     date_hierarchy = 'started_at'
    
#     ordering = ['-started_at']
    
#     list_per_page = 100
    
#     def child_link(self, obj):
#         """Link to child's profile"""
#         url = reverse('admin:app_child_change', args=[obj.child.id])
#         return format_html('<a href="{}">{}</a>', url, obj.child.name)
#     child_link.short_description = 'Child'
    
#     def duration_display(self, obj):
#         """Display session duration"""
#         if obj.duration_minutes:
#             minutes = int(obj.duration_minutes)
#             seconds = int((obj.duration_minutes - minutes) * 60)
#             return f"{minutes}m {seconds}s"
#         return '-'
#     duration_display.short_description = 'Duration'
    
#     def attempts_display(self, obj):
#         """Display attempts count"""
#         return f"{obj.correct_answers}/{obj.total_attempts}"
#     attempts_display.short_description = 'Correct/Total'
    
#     def accuracy_display(self, obj):
#         """Display accuracy with color coding"""
#         if obj.total_attempts == 0:
#             return '-'
        
#         accuracy = obj.accuracy_rate
        
#         if accuracy >= 80:
#             color = 'green'
#         elif accuracy >= 60:
#             color = 'orange'
#         else:
#             color = 'red'
        
#         return format_html(
#             '<span style="color: {}; font-weight: bold;">{:.1f}%</span>',
#             color,
#             accuracy
#         )
#     accuracy_display.short_description = 'Accuracy'
    
#     def performance_summary(self, obj):
#         """Detailed performance summary"""
#         attempts = obj.attempts.all()
        
#         if not attempts:
#             return "No attempts recorded"
        
#         # Calculate statistics
#         voice_attempts = attempts.filter(input_method_used='voice').count()
#         touch_attempts = attempts.filter(input_method_used='touch').count()
#         caregiver_attempts = attempts.filter(input_method_used='caregiver').count()
        
#         avg_response_time = attempts.filter(
#             response_time_seconds__isnull=False
#         ).aggregate(Avg('response_time_seconds'))['response_time_seconds__avg']
        
#         summary = f"""
#         <div style="padding: 10px; background: #f5f5f5; border-radius: 5px;">
#             <strong>Input Methods Used:</strong><br/>
#             - Touch: {touch_attempts} attempts<br/>
#             - Voice: {voice_attempts} attempts<br/>
#             - Caregiver: {caregiver_attempts} attempts<br/>
#             <br/>
#             <strong>Average Response Time:</strong> {avg_response_time:.2f}s<br/>
#             <strong>Stars Earned:</strong> {obj.stars_earned} ⭐
#         </div>
#         """
        
#         return mark_safe(summary)
#     performance_summary.short_description = 'Performance Summary'
    
#     def has_add_permission(self, request):
#         """Disable manual session creation"""
#         return False
    
#     def has_delete_permission(self, request, obj=None):
#         """Allow deletion only for incomplete sessions"""
#         if obj and not obj.is_complete:
#             return True
#         return False


# ============================================
# ACTION ATTEMPT ADMIN
# ============================================

# @admin.register(ActionAttempt)
# class ActionAttemptAdmin(admin.ModelAdmin):
#     """Admin interface for individual attempts"""
    
#     list_display = [
#         'id',
#         'session_link',
#         'action_image',
#         'child_response',
#         'result_display',
#         'input_method_used',
#         'response_time_seconds',
#         'confidence_display',
#         'timestamp'
#     ]
    
#     list_filter = [
#         'is_correct',
#         'input_method_used',
#         'needs_review',
#         'timestamp'
#     ]
    
#     search_fields = [
#         'child_response',
#         'action_image__action_name',
#         'session__child__name'
#     ]
    
#     readonly_fields = [
#         'session',
#         'action_image',
#         'child_response',
#         'is_correct',
#         'response_time_seconds',
#         'input_method_used',
#         'confidence_score',
#         'timestamp',
#         'action_image_preview'
#     ]
    
#     fieldsets = (
#         ('Attempt Information', {
#             'fields': (
#                 'session',
#                 'action_image',
#                 'action_image_preview'
#             )
#         }),
#         ('Response Details', {
#             'fields': (
#                 'child_response',
#                 'is_correct',
#                 'input_method_used',
#                 'response_time_seconds',
#                 'confidence_score'
#             )
#         }),
#         ('Metadata', {
#             'fields': (
#                 'needs_review',
#                 'timestamp'
#             )
#         })
#     )
    
#     date_hierarchy = 'timestamp'
    
#     ordering = ['-timestamp']
    
#     list_per_page = 200
    
#     def session_link(self, obj):
#         """Link to session"""
#         url = reverse('admin:app_actionactivitysession_change', args=[obj.session.id])
#         return format_html('<a href="{}">Session #{}</a>', url, obj.session.id)
#     session_link.short_description = 'Session'
    
#     def result_display(self, obj):
#         """Display result with icon"""
#         if obj.is_correct:
#             return format_html('<span style="color: green; font-size: 18px;">✓</span>')
#         else:
#             return format_html('<span style="color: red; font-size: 18px;">✗</span>')
#     result_display.short_description = 'Result'
    
#     def confidence_display(self, obj):
#         """Display confidence score with color"""
#         if obj.confidence_score is None:
#             return '-'
        
#         confidence = obj.confidence_score * 100
        
#         if confidence >= 80:
#             color = 'green'
#         elif confidence >= 60:
#             color = 'orange'
#         else:
#             color = 'red'
        
#         return format_html(
#             '<span style="color: {};">{:.1f}%</span>',
#             color,
#             confidence
#         )
#     confidence_display.short_description = 'Confidence'
    
#     def action_image_preview(self, obj):
#         """Show action image"""
#         if obj.action_image.image_url:
#             return format_html(
#                 '<img src="{}" style="max-width: 300px; border-radius: 8px;" />',
#                 obj.action_image.image_url
#             )
#         return '-'
#     action_image_preview.short_description = 'Action Image'
    
#     def has_add_permission(self, request):
#         """Disable manual attempt creation"""
#         return False


# ============================================
# CHILD ACTION PROFILE ADMIN
# ============================================

# @admin.register(ChildActionProfile)
# class ChildActionProfileAdmin(admin.ModelAdmin):
#     """Admin interface for child learning profiles"""
    
#     list_display = [
#         'child_link',
#         'current_difficulty_level',
#         'overall_accuracy_display',
#         'total_sessions',
#         'mastered_count',
#         'struggling_count',
#         'current_streak',
#         'longest_streak',
#         'last_activity',
#         'preferred_input_mode'
#     ]
    
#     list_filter = [
#         'current_difficulty_level',
#         'preferred_input_mode',
#         'last_activity'
#     ]
    
#     search_fields = [
#         'child__name',
#         'child__user__email'
#     ]
    
#     readonly_fields = [
#         'child',
#         'overall_accuracy',
#         'mastered_count',
#         'struggling_count',
#         'created_at',
#         'updated_at',
#         'detailed_statistics',
#         'mastered_actions_display',
#         'struggling_actions_display'
#     ]
    
#     fieldsets = (
#         ('Child Information', {
#             'fields': ('child',)
#         }),
#         ('Current Status', {
#             'fields': (
#                 'current_difficulty_level',
#                 'preferred_input_mode',
#                 'last_activity'
#             )
#         }),
#         ('Performance Metrics', {
#             'fields': (
#                 'total_sessions',
#                 'total_attempts',
#                 'total_correct',
#                 'overall_accuracy',
#                 'average_session_duration'
#             )
#         }),
#         ('Streaks', {
#             'fields': (
#                 'current_streak',
#                 'longest_streak'
#             )
#         }),
#         ('Learning Progress', {
#             'fields': (
#                 'mastered_count',
#                 'mastered_actions_display',
#                 'struggling_count',
#                 'struggling_actions_display'
#             )
#         }),
#         ('Detailed Statistics', {
#             'fields': ('detailed_statistics',),
#             'classes': ('collapse',)
#         }),
#         ('Metadata', {
#             'fields': (
#                 'created_at',
#                 'updated_at'
#             ),
#             'classes': ('collapse',)
#         })
#     )
    
#     ordering = ['-last_activity']
    
#     list_per_page = 50
    
#     def child_link(self, obj):
#         """Link to child"""
#         url = reverse('admin:app_child_change', args=[obj.child.id])
#         return format_html('<a href="{}">{}</a>', url, obj.child.name)
#     child_link.short_description = 'Child'
    
#     def overall_accuracy_display(self, obj):
#         """Display overall accuracy with color"""
#         accuracy = obj.overall_accuracy
        
#         if obj.total_attempts == 0:
#             return '-'
        
#         if accuracy >= 80:
#             color = 'green'
#         elif accuracy >= 60:
#             color = 'orange'
#         else:
#             color = 'red'
        
#         return format_html(
#             '<span style="color: {}; font-weight: bold;">{:.1f}%</span>',
#             color,
#             accuracy
#         )
#     overall_accuracy_display.short_description = 'Accuracy'
    
#     def mastered_actions_display(self, obj):
#         """Display mastered actions list"""
#         if not obj.mastered_actions:
#             return "No actions mastered yet"
        
#         actions = ActionImage.objects.filter(id__in=obj.mastered_actions)
#         action_list = '<ul style="margin: 0; padding-left: 20px;">'
#         for action in actions:
#             action_list += f'<li>{action.action_name} (Level {action.difficulty})</li>'
#         action_list += '</ul>'
        
#         return mark_safe(action_list)
#     mastered_actions_display.short_description = 'Mastered Actions'
    
#     def struggling_actions_display(self, obj):
#         """Display struggling actions list"""
#         if not obj.struggling_actions:
#             return "No struggling actions"
        
#         actions = ActionImage.objects.filter(id__in=obj.struggling_actions)
#         action_list = '<ul style="margin: 0; padding-left: 20px; color: orange;">'
#         for action in actions:
#             action_list += f'<li>{action.action_name} (Level {action.difficulty})</li>'
#         action_list += '</ul>'
        
#         return mark_safe(action_list)
#     struggling_actions_display.short_description = 'Needs Practice'
    
#     def detailed_statistics(self, obj):
#         """Show detailed statistics"""
#         sessions = ActionActivitySession.objects.filter(
#             child=obj.child,
#             completed_at__isnull=False
#         ).order_by('-completed_at')[:10]
        
#         if not sessions:
#             return "No completed sessions yet"
        
#         stats_html = """
#         <div style="padding: 15px; background: #f5f5f5; border-radius: 5px;">
#             <h3 style="margin-top: 0;">Recent Performance</h3>
#         """
        
#         for session in sessions:
#             stats_html += f"""
#             <div style="margin-bottom: 10px; padding: 10px; background: white; border-radius: 3px;">
#                 <strong>{session.started_at.strftime('%Y-%m-%d %H:%M')}</strong><br/>
#                 Level: {session.difficulty_level} | 
#                 Accuracy: {session.accuracy_rate:.1f}% | 
#                 Stars: {session.stars_earned} ⭐<br/>
#                 Duration: {session.duration_minutes:.1f} minutes
#             </div>
#             """
        
#         stats_html += "</div>"
        
#         return mark_safe(stats_html)
#     detailed_statistics.short_description = 'Recent Sessions'
    
#     def has_add_permission(self, request):
#         """Profiles are auto-created"""
#         return False
    
#     def has_delete_permission(self, request, obj=None):
#         """Prevent accidental deletion"""
#         return request.user.is_superuser


# ============================================
# CUSTOM ADMIN ACTIONS
# ============================================

def export_session_data(modeladmin, request, queryset):
    """Export session data as CSV"""
    import csv
    from django.http import HttpResponse
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="action_sessions.csv"'
    
    writer = csv.writer(response)
    writer.writerow([
        'Session ID', 'Child Name', 'Started At', 'Completed At',
        'Difficulty', 'Attempts', 'Correct', 'Accuracy', 'Stars Earned'
    ])
    
    for session in queryset:
        writer.writerow([
            session.id,
            session.child.name,
            session.started_at,
            session.completed_at,
            session.difficulty_level,
            session.total_attempts,
            session.correct_answers,
            session.accuracy_rate,
            session.stars_earned
        ])
    
    return response

export_session_data.short_description = 'Export session data to CSV'

# Register the action
ActionActivitySessionAdmin.actions = [export_session_data]