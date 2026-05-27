# from django.urls import path, include
# from rest_framework.routers import DefaultRouter
# from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
# from . import views

# router = DefaultRouter()
# router.register(r'children', views.ChildViewSet, basename='child')
# router.register(r'speech/cards', views.SpeechCardViewSet, basename='speech-card')
# router.register(r'stories', views.StoryViewSet, basename='story')
# router.register(r'schedules', views.ScheduleTaskViewSet, basename='schedule')
# router.register(r'rewards', views.RewardViewSet, basename='reward')
# router.register(r'progress', views.ProgressEntryViewSet, basename='progress')

# urlpatterns = [
#     # Authentication
#     path('auth/signup/', views.UserRegistrationView.as_view(), name='signup'),
#     path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain'),
#     path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
#     path('auth/profile/', views.get_user_profile, name='profile'),
    
#     # Subscriptions
#     path('subscription/create-checkout-session/', views.create_checkout_session, name='create-checkout'),
#     path('subscription/webhook/', views.stripe_webhook, name='stripe-webhook'),
#     path('subscription/status/', views.get_subscription_status, name='subscription-status'),
#     path('subscription/cancel/', views.cancel_subscription, name='cancel-subscription'),
#     path('subscription/manual-activate/', views.manual_activate_subscription, name='manual-activate'),
    
#     # Rewards
#     path('rewards/redeem/', views.redeem_reward, name='redeem-reward'),
    
#     # Stats
#     path('stats/child/<int:child_id>/', views.get_child_stats, name='child-stats'),
    
#     # Router URLs
#     path('', include(router.urls)),
# ]
from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('auth/signup/', views.signup, name='signup'),
    path('auth/login/', views.login, name='login'),
    path('auth/profile/', views.profile, name='profile'),
    
    # Children
    path('children/', views.children_list, name='children-list'),
    path('children/<int:pk>/', views.child_detail, name='child-detail'),
    
    # Stats (FIX FOR YOUR ERROR)
    path('stats/child/<int:child_id>/', views.get_child_stats, name='child-stats'),
    
    # Speech Cards
    path('speech/cards/', views.speech_cards_list, name='speech-cards'),
    
    # Stories
    path('stories/', views.stories_list, name='stories-list'),
    path('stories/<int:pk>/', views.story_detail, name='story-detail'),
    
    # Schedule Tasks
    path('schedules/', views.schedule_tasks_list, name='schedules-list'),
    path('schedules/<int:pk>/', views.schedule_task_detail, name='schedule-detail'),
    
    # Rewards
    path('rewards/', views.rewards_list, name='rewards-list'),
    path('rewards/redeem/', views.redeem_reward, name='redeem-reward'),
    
    # Progress
    path('progress/', views.progress_list, name='progress-list'),
    
    # Subscription
    path('subscription/create-checkout-session/', views.create_checkout_session, name='create-checkout'),
    path('subscription/webhook/', views.stripe_webhook, name='stripe-webhook'),
    path('subscription/status/', views.subscription_status, name='subscription-status'),
    path('subscription/cancel/', views.cancel_subscription, name='cancel-subscription'),
    path('subscription/manual-activate/', views.manual_activate_subscription, name='manual-activate'),
    # Action Images
    path('actions/images/', views.get_action_images, name='action-images-list'),
    path('actions/images/next/', views.get_next_action_image, name='action-images-next'),
    
    # Session Management
    path('actions/sessions/start/', views.start_action_session, name='action-session-start'),
    path('actions/sessions/complete/', views.complete_action_session, name='action-session-complete'),
    path('actions/attempts/submit/', views.submit_action_attempt, name='action-attempt-submit'),
    
    # Profile & Analytics
    path('actions/profile/<int:child_id>/', views.get_child_action_profile, name='action-profile'),
    path('actions/analytics/<int:child_id>/', views.get_action_analytics, name='action-analytics'),
]



