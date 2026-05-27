# from rest_framework import viewsets, status, generics
# from rest_framework.decorators import api_view, permission_classes, action
# from rest_framework.permissions import IsAuthenticated, AllowAny
# from rest_framework.response import Response
# from rest_framework_simplejwt.views import TokenObtainPairView
# from django.contrib.auth import get_user_model
# from django.utils import timezone
# from django.conf import settings
# from django.views.decorators.csrf import csrf_exempt
# from django.http import JsonResponse
# from datetime import timedelta, datetime
# import stripe
# import json

# from .models import (
#     Child, Subscription, SpeechCard, Story,
#     ScheduleTask, Reward, ProgressEntry, StarBalance, RewardRedemption
# )
# from .serializers import (
#     UserSerializer, UserRegistrationSerializer, ChildSerializer,
#     SubscriptionSerializer, SpeechCardSerializer, StorySerializer,
#     ScheduleTaskSerializer, RewardSerializer, ProgressEntrySerializer,
#     StarBalanceSerializer, RewardRedemptionSerializer, CheckoutSessionSerializer,
#     ManualSubscriptionSerializer
# )

# User = get_user_model()
# stripe.api_key = settings.STRIPE_SECRET_KEY


# # Authentication Views
# class UserRegistrationView(generics.CreateAPIView):
#     permission_classes = [AllowAny]
#     serializer_class = UserRegistrationSerializer
    
#     def create(self, request, *args, **kwargs):
#         serializer = self.get_serializer(data=request.data)
#         serializer.is_valid(raise_exception=True)
#         user = serializer.save()
        
#         # Create star balance for user
#         return Response({
#             'id': user.id,
#             'email': user.email,
#             'username': user.username
#         }, status=status.HTTP_201_CREATED)


# @api_view(['GET'])
# @permission_classes([IsAuthenticated])
# def get_user_profile(request):
#     serializer = UserSerializer(request.user)
#     return Response(serializer.data)


# # Child ViewSet
# class ChildViewSet(viewsets.ModelViewSet):
#     serializer_class = ChildSerializer
#     permission_classes = [IsAuthenticated]
    
#     def get_queryset(self):
#         return Child.objects.filter(user=self.request.user)
    
#     def perform_create(self, serializer):
#         child = serializer.save(user=self.request.user)
#         # Create star balance for child
#         StarBalance.objects.create(child=child)


# # Speech Module Views
# class SpeechCardViewSet(viewsets.ReadOnlyModelViewSet):
#     queryset = SpeechCard.objects.all()
#     serializer_class = SpeechCardSerializer
#     permission_classes = [IsAuthenticated]
    
#     def get_queryset(self):
#         queryset = SpeechCard.objects.all()
#         category = self.request.query_params.get('category', None)
#         if category:
#             queryset = queryset.filter(category=category)
#         return queryset


# class StoryViewSet(viewsets.ReadOnlyModelViewSet):
#     queryset = Story.objects.filter(published=True)
#     serializer_class = StorySerializer
#     permission_classes = [IsAuthenticated]


# # Autism Module Views
# class ScheduleTaskViewSet(viewsets.ModelViewSet):
#     serializer_class = ScheduleTaskSerializer
#     permission_classes = [IsAuthenticated]
    
#     def get_queryset(self):
#         child_id = self.request.query_params.get('child_id')
#         if child_id:
#             return ScheduleTask.objects.filter(
#                 child__id=child_id,
#                 child__user=self.request.user
#             )
#         return ScheduleTask.objects.filter(child__user=self.request.user)


# # Rewards Views
# class RewardViewSet(viewsets.ReadOnlyModelViewSet):
#     queryset = Reward.objects.filter(active=True)
#     serializer_class = RewardSerializer
#     permission_classes = [IsAuthenticated]


# @api_view(['POST'])
# @permission_classes([IsAuthenticated])
# def redeem_reward(request):
#     """Redeem a reward for stars"""
#     reward_id = request.data.get('reward_id')
#     child_id = request.data.get('child_id')
    
#     try:
#         reward = Reward.objects.get(id=reward_id, active=True)
#         child = Child.objects.get(id=child_id, user=request.user)
#         star_balance = StarBalance.objects.get(child=child)
        
#         if star_balance.available_stars < reward.stars_required:
#             return Response(
#                 {'error': 'Insufficient stars'},
#                 status=status.HTTP_400_BAD_REQUEST
#             )
        
#         # Deduct stars
#         star_balance.available_stars -= reward.stars_required
#         star_balance.save()
        
#         # Create redemption record
#         redemption = RewardRedemption.objects.create(
#             child=child,
#             reward=reward,
#             stars_spent=reward.stars_required
#         )
        
#         return Response({
#             'message': 'Reward redeemed successfully',
#             'remaining_stars': star_balance.available_stars
#         })
        
#     except (Reward.DoesNotExist, Child.DoesNotExist, StarBalance.DoesNotExist):
#         return Response(
#             {'error': 'Invalid reward or child'},
#             status=status.HTTP_404_NOT_FOUND
#         )


# # Progress Tracking
# class ProgressEntryViewSet(viewsets.ModelViewSet):
#     serializer_class = ProgressEntrySerializer
#     permission_classes = [IsAuthenticated]
    
#     def get_queryset(self):
#         queryset = ProgressEntry.objects.filter(child__user=self.request.user)
#         child_id = self.request.query_params.get('child_id')
#         module = self.request.query_params.get('module')
        
#         if child_id:
#             queryset = queryset.filter(child__id=child_id)
#         if module:
#             queryset = queryset.filter(module=module)
        
#         return queryset.order_by('-timestamp')
    
#     def perform_create(self, serializer):
#         progress = serializer.save()
        
#         # Award stars if successful
#         if progress.success:
#             stars_to_award = progress.stars_earned or 1
#             star_balance, _ = StarBalance.objects.get_or_create(child=progress.child)
#             star_balance.total_stars += stars_to_award
#             star_balance.available_stars += stars_to_award
#             star_balance.save()


# @api_view(['GET'])
# @permission_classes([IsAuthenticated])
# def get_child_stats(request, child_id):
#     """Get statistics for a child"""
#     try:
#         child = Child.objects.get(id=child_id, user=request.user)
        
#         # Get progress entries
#         progress_entries = ProgressEntry.objects.filter(child=child)
        
#         # Calculate stats
#         total_activities = progress_entries.count()
#         successful_activities = progress_entries.filter(success=True).count()
        
#         # Get star balance
#         star_balance = StarBalance.objects.get(child=child)
        
#         # Weekly progress
#         week_ago = timezone.now() - timedelta(days=7)
#         weekly_progress = progress_entries.filter(timestamp__gte=week_ago)
        
#         weekly_data = {}
#         for entry in weekly_progress:
#             date_key = entry.timestamp.strftime('%Y-%m-%d')
#             if date_key not in weekly_data:
#                 weekly_data[date_key] = {'total': 0, 'success': 0}
#             weekly_data[date_key]['total'] += 1
#             if entry.success:
#                 weekly_data[date_key]['success'] += 1
        
#         return Response({
#             'child_name': child.name,
#             'total_activities': total_activities,
#             'successful_activities': successful_activities,
#             'success_rate': (successful_activities / total_activities * 100) if total_activities > 0 else 0,
#             'total_stars': star_balance.total_stars,
#             'available_stars': star_balance.available_stars,
#             'weekly_progress': weekly_data
#         })
        
#     except Child.DoesNotExist:
#         return Response({'error': 'Child not found'}, status=status.HTTP_404_NOT_FOUND)


# # Subscription Views
# @api_view(['POST'])
# @permission_classes([IsAuthenticated])
# def create_checkout_session(request):
#     """Create Stripe checkout session"""
#     serializer = CheckoutSessionSerializer(data=request.data)
#     serializer.is_valid(raise_exception=True)
    
#     plan = serializer.validated_data['plan']
#     success_url = serializer.validated_data['success_url']
#     cancel_url = serializer.validated_data['cancel_url']
    
#     # Define prices (replace with your actual Stripe price IDs)
#     prices = {
#         'monthly': 'price_monthly_placeholder',  # Replace with actual Stripe price ID
#         'yearly': 'price_yearly_placeholder'     # Replace with actual Stripe price ID
#     }
    
#     try:
#         # Get or create Stripe customer
#         subscription_detail, created = Subscription.objects.get_or_create(
#             user=request.user,
#             defaults={'plan': plan}
#         )
        
#         if not subscription_detail.stripe_customer_id:
#             customer = stripe.Customer.create(
#                 email=request.user.email,
#                 metadata={'user_id': request.user.id}
#             )
#             subscription_detail.stripe_customer_id = customer.id
#             subscription_detail.save()
        
#         # Create checkout session
#         checkout_session = stripe.checkout.Session.create(
#             customer=subscription_detail.stripe_customer_id,
#             payment_method_types=['card'],
#             line_items=[{
#                 'price': prices[plan],
#                 'quantity': 1,
#             }],
#             mode='subscription',
#             success_url=success_url,
#             cancel_url=cancel_url,
#             metadata={
#                 'user_id': request.user.id,
#                 'plan': plan
#             }
#         )
        
#         return Response({
#             'checkout_url': checkout_session.url,
#             'session_id': checkout_session.id
#         })
        
#     except Exception as e:
#         return Response(
#             {'error': str(e)},
#             status=status.HTTP_400_BAD_REQUEST
#         )


# @csrf_exempt
# def stripe_webhook(request):
#     """Handle Stripe webhooks"""
#     payload = request.body
#     sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    
#     try:
#         event = stripe.Webhook.construct_event(
#             payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
#         )
#     except ValueError:
#         return JsonResponse({'error': 'Invalid payload'}, status=400)
#     except stripe.error.SignatureVerificationError:
#         return JsonResponse({'error': 'Invalid signature'}, status=400)
    
#     # Handle events
#     if event['type'] == 'checkout.session.completed':
#         session = event['data']['object']
#         handle_checkout_completed(session)
    
#     elif event['type'] == 'customer.subscription.updated':
#         subscription = event['data']['object']
#         handle_subscription_updated(subscription)
    
#     elif event['type'] == 'customer.subscription.deleted':
#         subscription = event['data']['object']
#         handle_subscription_deleted(subscription)
    
#     return JsonResponse({'status': 'success'})


# def handle_checkout_completed(session):
#     """Handle successful checkout"""
#     user_id = session['metadata'].get('user_id')
#     plan = session['metadata'].get('plan')
    
#     try:
#         user = User.objects.get(id=user_id)
#         subscription_detail = Subscription.objects.get(user=user)
        
#         # Get the subscription from Stripe
#         stripe_subscription = stripe.Subscription.retrieve(session['subscription'])
        
#         # Update subscription
#         subscription_detail.stripe_subscription_id = stripe_subscription.id
#         subscription_detail.plan = plan
#         subscription_detail.status = 'active'
#         subscription_detail.start_date = timezone.now()
        
#         # Calculate expiry
#         if plan == 'monthly':
#             expiry = timezone.now() + timedelta(days=30)
#         else:
#             expiry = timezone.now() + timedelta(days=365)
        
#         subscription_detail.expiry_date = expiry
#         subscription_detail.save()
        
#         # Update user
#         user.is_subscribed = True
#         user.subscription_plan = plan
#         user.subscription_expiry = expiry.date()
#         user.save()
        
#     except User.DoesNotExist:
#         pass


# def handle_subscription_updated(stripe_subscription):
#     """Handle subscription updates"""
#     try:
#         subscription_detail = Subscription.objects.get(
#             stripe_subscription_id=stripe_subscription['id']
#         )
        
#         subscription_detail.status = stripe_subscription['status']
#         subscription_detail.save()
        
#         # Update user
#         user = subscription_detail.user
#         user.is_subscribed = stripe_subscription['status'] == 'active'
#         user.save()
        
#     except Subscription.DoesNotExist:
#         pass


# def handle_subscription_deleted(stripe_subscription):
#     """Handle subscription cancellation"""
#     try:
#         subscription_detail = Subscription.objects.get(
#             stripe_subscription_id=stripe_subscription['id']
#         )
        
#         subscription_detail.status = 'canceled'
#         subscription_detail.save()
        
#         # Update user
#         user = subscription_detail.user
#         user.is_subscribed = False
#         user.save()
        
#     except Subscription.DoesNotExist:
#         pass


# @api_view(['GET'])
# @permission_classes([IsAuthenticated])
# def get_subscription_status(request):
#     """Get current subscription status"""
#     try:
#         subscription_detail = Subscription.objects.get(user=request.user)
#         serializer = SubscriptionSerializer(subscription_detail)
#         return Response(serializer.data)
#     except Subscription.DoesNotExist:
#         return Response({
#             'status': 'no_subscription',
#             'is_subscribed': request.user.is_subscribed
#         })


# @api_view(['POST'])
# @permission_classes([IsAuthenticated])
# def cancel_subscription(request):
#     """Cancel current subscription"""
#     try:
#         subscription_detail = Subscription.objects.get(user=request.user)
        
#         if subscription_detail.stripe_subscription_id:
#             # Cancel in Stripe
#             stripe.Subscription.delete(subscription_detail.stripe_subscription_id)
        
#         subscription_detail.status = 'canceled'
#         subscription_detail.save()
        
#         request.user.is_subscribed = False
#         request.user.save()
        
#         return Response({'message': 'Subscription canceled successfully'})
        
#     except Subscription.DoesNotExist:
#         return Response(
#             {'error': 'No subscription found'},
#             status=status.HTTP_404_NOT_FOUND
#         )


# @api_view(['POST'])
# @permission_classes([IsAuthenticated])
# def manual_activate_subscription(request):
#     """Manually activate subscription (for admin/therapist)"""
#     if not request.user.is_staff:
#         return Response(
#             {'error': 'Permission denied'},
#             status=status.HTTP_403_FORBIDDEN
#         )
    
#     serializer = ManualSubscriptionSerializer(data=request.data)
#     serializer.is_valid(raise_exception=True)
    
#     user_id = serializer.validated_data['user_id']
#     plan = serializer.validated_data['plan']
#     duration_months = serializer.validated_data['duration_months']
    
#     try:
#         user = User.objects.get(id=user_id)
#         subscription_detail, created = Subscription.objects.get_or_create(
#             user=user,
#             defaults={'plan': plan}
#         )
        
#         subscription_detail.plan = plan
#         subscription_detail.status = 'active'
#         subscription_detail.is_manual = True
#         subscription_detail.start_date = timezone.now()
#         subscription_detail.expiry_date = timezone.now() + timedelta(days=30 * duration_months)
#         subscription_detail.save()
        
#         user.is_subscribed = True
#         user.subscription_plan = plan
#         user.subscription_expiry = subscription_detail.expiry_date.date()
#         user.save()
        
#         return Response({
#             'message': 'Subscription activated successfully',
#             'expiry_date': subscription_detail.expiry_date
#         })
        
#     except User.DoesNotExist:
#         return Response(
#             {'error': 'User not found'},
#             status=status.HTTP_404_NOT_FOUND
#         )


from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.utils import timezone
from datetime import timedelta
from collections import defaultdict
import stripe
from django.conf import settings
from rest_framework.pagination import PageNumberPagination

from .models import (
    User, Child, Subscription, SpeechCard, Story, 
    ScheduleTask, Reward, ProgressEntry, StarBalance, RewardRedemption
)
from .serializers import (
    UserSerializer, ChildSerializer, SubscriptionSerializer,
    SpeechCardSerializer, StorySerializer, ScheduleTaskSerializer,
    RewardSerializer, ProgressEntrySerializer
)

# Configure Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY


# ============================================
# AUTHENTICATION VIEWS
# ============================================

@api_view(['POST'])
@permission_classes([AllowAny])
def signup(request):
    """User registration"""
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        # Check if passwords match
        if request.data.get('password') != request.data.get('password2'):
            return Response(
                {'non_field_errors': ["Passwords don't match"]},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        user = serializer.save()
        user.set_password(request.data['password'])
        user.save()
        
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """User login with JWT tokens"""
    email = request.data.get('email')
    password = request.data.get('password')
    
    user = authenticate(username=email, password=password)
    
    if user is not None:
        refresh = RefreshToken.for_user(user)
        return Response({
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        })
    
    return Response(
        {'detail': 'Invalid credentials'},
        status=status.HTTP_401_UNAUTHORIZED
    )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile(request):
    """Get current user profile"""
    # Refresh user from database to get latest data
    user = User.objects.get(id=request.user.id)
    serializer = UserSerializer(user)
    return Response(serializer.data)


# ============================================
# CHILDREN VIEWS
# ============================================

from rest_framework.pagination import PageNumberPagination

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def children_list(request):
    """List all children or create new child"""
    if request.method == 'GET':
        children = Child.objects.filter(user=request.user)
        
        # Return paginated response to match frontend expectation
        paginator = PageNumberPagination()
        paginator.page_size = 50
        result_page = paginator.paginate_queryset(children, request)
        serializer = ChildSerializer(result_page, many=True)
        
        return Response({
            'count': children.count(),
            'next': None,
            'previous': None,
            'results': serializer.data
        })
    
    elif request.method == 'POST':
        serializer = ChildSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def child_detail(request, pk):
    """Retrieve, update or delete a child"""
    try:
        child = Child.objects.get(pk=pk, user=request.user)
    except Child.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'GET':
        serializer = ChildSerializer(child)
        return Response(serializer.data)
    
    elif request.method == 'PUT':
        serializer = ChildSerializer(child, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        child.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# ============================================
# STATS VIEW (FIX FOR YOUR ERROR)
# ============================================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_child_stats(request, child_id):
    """Get statistics for a specific child"""
    try:
        # Check if child exists and belongs to user
        child = Child.objects.get(id=child_id, user=request.user)
        
        # Get progress entries for this child
        progress_entries = ProgressEntry.objects.filter(child=child)
        
        # Calculate stats
        total_activities = progress_entries.count()
        successful_activities = progress_entries.filter(success=True).count()
        success_rate = (successful_activities / total_activities * 100) if total_activities > 0 else 0
        
        # Get star balance
        star_balance, created = StarBalance.objects.get_or_create(
            child=child,
            defaults={'total_stars': 0, 'available_stars': 0}
        )
        
        # Get weekly progress (last 7 days)
        today = timezone.now().date()
        week_ago = today - timedelta(days=7)
        weekly_entries = progress_entries.filter(timestamp__date__gte=week_ago)
        
        # Group by date
        weekly_progress = defaultdict(lambda: {'total': 0, 'success': 0})
        for entry in weekly_entries:
            date_key = entry.timestamp.date().isoformat()
            weekly_progress[date_key]['total'] += 1
            if entry.success:
                weekly_progress[date_key]['success'] += 1
        
        return Response({
            'child_name': child.name,
            'total_activities': total_activities,
            'successful_activities': successful_activities,
            'success_rate': round(success_rate, 2),
            'total_stars': star_balance.total_stars,
            'available_stars': star_balance.available_stars,
            'weekly_progress': dict(weekly_progress)
        })
        
    except Child.DoesNotExist:
        return Response({'error': 'Child not found'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ============================================
# SPEECH CARDS VIEWS
# ============================================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def speech_cards_list(request):
    """List speech cards with optional category filter"""
    category = request.GET.get('category', None)
    
    if category:
        cards = SpeechCard.objects.filter(category=category)
    else:
        cards = SpeechCard.objects.all()
    
    serializer = SpeechCardSerializer(cards, many=True)
    return Response(serializer.data)


# ============================================
# STORIES VIEWS
# ============================================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def stories_list(request):
    """List all published stories"""
    stories = Story.objects.filter(published=True)
    serializer = StorySerializer(stories, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def story_detail(request, pk):
    """Get a specific story"""
    try:
        story = Story.objects.get(pk=pk, published=True)
        serializer = StorySerializer(story)
        return Response(serializer.data)
    except Story.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)


# ============================================
# SCHEDULE TASKS VIEWS
# ============================================

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def schedule_tasks_list(request):
    """List or create schedule tasks"""
    if request.method == 'GET':
        child_id = request.GET.get('child_id')
        if child_id:
            tasks = ScheduleTask.objects.filter(child_id=child_id).order_by('order')
        else:
            tasks = ScheduleTask.objects.filter(child__user=request.user).order_by('order')
        
        serializer = ScheduleTaskSerializer(tasks, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        serializer = ScheduleTaskSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def schedule_task_detail(request, pk):
    """Update or delete a schedule task"""
    try:
        task = ScheduleTask.objects.get(pk=pk, child__user=request.user)
    except ScheduleTask.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'PUT':
        serializer = ScheduleTaskSerializer(task, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        task.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# ============================================
# REWARDS VIEWS
# ============================================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def rewards_list(request):
    """List all active rewards"""
    rewards = Reward.objects.filter(active=True)
    serializer = RewardSerializer(rewards, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def redeem_reward(request):
    """Redeem a reward using stars"""
    reward_id = request.data.get('reward_id')
    child_id = request.data.get('child_id')
    
    try:
        reward = Reward.objects.get(id=reward_id, active=True)
        child = Child.objects.get(id=child_id, user=request.user)
        star_balance = StarBalance.objects.get(child=child)
        
        if star_balance.available_stars >= reward.stars_required:
            # Deduct stars
            star_balance.available_stars -= reward.stars_required
            star_balance.save()
            
            # Create redemption record
            RewardRedemption.objects.create(
                child=child,
                reward=reward,
                stars_spent=reward.stars_required
            )
            
            return Response({
                'message': 'Reward redeemed successfully',
                'remaining_stars': star_balance.available_stars
            })
        else:
            return Response(
                {'error': 'Insufficient stars'},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    except (Reward.DoesNotExist, Child.DoesNotExist, StarBalance.DoesNotExist):
        return Response(
            {'error': 'Invalid reward or child'},
            status=status.HTTP_404_NOT_FOUND
        )


# ============================================
# PROGRESS TRACKING VIEWS
# ============================================

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def progress_list(request):
    """List or create progress entries"""
    if request.method == 'GET':
        child_id = request.GET.get('child_id')
        module = request.GET.get('module')
        
        progress = ProgressEntry.objects.filter(child__user=request.user)
        
        if child_id:
            progress = progress.filter(child_id=child_id)
        if module:
            progress = progress.filter(module=module)
        
        progress = progress.order_by('-timestamp')
        serializer = ProgressEntrySerializer(progress, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        serializer = ProgressEntrySerializer(data=request.data)
        if serializer.is_valid():
            entry = serializer.save()
            
            # Award stars if successful
            if entry.success and entry.stars_earned > 0:
                star_balance, created = StarBalance.objects.get_or_create(
                    child=entry.child,
                    defaults={'total_stars': 0, 'available_stars': 0}
                )
                star_balance.total_stars += entry.stars_earned
                star_balance.available_stars += entry.stars_earned
                star_balance.save()
            
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ============================================
# SUBSCRIPTION VIEWS
# ============================================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_checkout_session(request):
    """Create Stripe checkout session"""
    plan = request.data.get('plan', 'monthly')
    success_url = request.data.get('success_url', 'http://localhost:5173/subscription/success')
    cancel_url = request.data.get('cancel_url', 'http://localhost:5173/subscription/cancel')
    
    try:
        # Stripe price IDs (you need to create these in Stripe dashboard)
        price_ids = {
            'monthly': 'price_XXXXXXXXXXXXXXXX',  # Replace with your Stripe price ID
            'yearly': 'price_YYYYYYYYYYYYYYYY',   # Replace with your Stripe price ID
        }
        
        session = stripe.checkout.Session.create(
            customer_email=request.user.email,
            payment_method_types=['card'],
            line_items=[{
                'price': price_ids.get(plan),
                'quantity': 1,
            }],
            mode='subscription',
            success_url=success_url,
            cancel_url=cancel_url,
            metadata={
                'user_id': request.user.id,
                'plan': plan,
            }
        )
        
        return Response({
            'checkout_url': session.url,
            'session_id': session.id
        })
    
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['POST'])
@permission_classes([AllowAny])
def stripe_webhook(request):
    """Handle Stripe webhooks"""
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_WEBHOOK_SECRET
        )
    except ValueError:
        return Response(status=status.HTTP_400_BAD_REQUEST)
    except stripe.error.SignatureVerificationError:
        return Response(status=status.HTTP_400_BAD_REQUEST)
    
    # Handle different event types
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        user_id = session['metadata']['user_id']
        plan = session['metadata']['plan']
        
        user = User.objects.get(id=user_id)
        user.is_subscribed = True
        user.subscription_plan = plan
        
        if plan == 'monthly':
            user.subscription_expiry = timezone.now().date() + timedelta(days=30)
        else:  # yearly
            user.subscription_expiry = timezone.now().date() + timedelta(days=365)
        
        user.save()
        
        # Create subscription record
        Subscription.objects.create(
            user=user,
            stripe_customer_id=session.get('customer'),
            stripe_subscription_id=session.get('subscription'),
            plan=plan,
            status='active',
            start_date=timezone.now(),
            expiry_date=user.subscription_expiry
        )
    
    return Response(status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def subscription_status(request):
    """Get current subscription status"""
    try:
        subscription = Subscription.objects.filter(user=request.user).latest('created_at')
        serializer = SubscriptionSerializer(subscription)
        return Response(serializer.data)
    except Subscription.DoesNotExist:
        return Response({'detail': 'No subscription found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def cancel_subscription(request):
    """Cancel subscription"""
    try:
        subscription = Subscription.objects.filter(user=request.user, status='active').latest('created_at')
        
        # Cancel in Stripe if it's a Stripe subscription
        if subscription.stripe_subscription_id:
            stripe.Subscription.delete(subscription.stripe_subscription_id)
        
        # Update local records
        subscription.status = 'canceled'
        subscription.save()
        
        request.user.is_subscribed = False
        request.user.save()
        
        return Response({'message': 'Subscription canceled successfully'})
    
    except Subscription.DoesNotExist:
        return Response({'error': 'No active subscription found'}, status=status.HTTP_404_NOT_FOUND)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def manual_activate_subscription(request):
    """Manually activate subscription (for offline payments)"""
    user_id = request.data.get('user_id')
    plan = request.data.get('plan', 'monthly')
    
    # Only allow admins/staff to manually activate
    if not request.user.is_staff:
        return Response(
            {'error': 'Permission denied'},
            status=status.HTTP_403_FORBIDDEN
        )
    
    try:
        user = User.objects.get(id=user_id)
        user.is_subscribed = True
        user.subscription_plan = plan
        
        if plan == 'monthly':
            expiry_date = timezone.now().date() + timedelta(days=30)
        else:
            expiry_date = timezone.now().date() + timedelta(days=365)
        
        user.subscription_expiry = expiry_date
        user.save()
        
        # Create subscription record
        Subscription.objects.create(
            user=user,
            plan=plan,
            status='active',
            start_date=timezone.now(),
            expiry_date=expiry_date,
            is_manual=True
        )
        
        return Response({
            'message': 'Subscription activated successfully',
            'user': UserSerializer(user).data
        })
    
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)
    


"""
Action Identification Activity Views
Add these to your existing views.py file
"""

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Count, Avg, Q
from datetime import timedelta
import random

from .models import (
    Child,
    ActionImage,
    ActionActivitySession,
    ActionAttempt,
    ChildActionProfile,
    ProgressEntry,
    StarBalance
)
from .serializers import (
    ActionImageSerializer,
    ActionActivitySessionSerializer,
    ActionActivitySessionCreateSerializer,
    ActionAttemptSerializer,
    ActionAttemptCreateSerializer,
    ChildActionProfileSerializer,
    ActionSessionCompleteSerializer
)


# ============================================
# ACTION IMAGE ENDPOINTS
# ============================================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_action_images(request):
    """
    Get action images filtered by difficulty and category
    Returns randomized selection for variety
    """
    difficulty = request.GET.get('difficulty', 1)
    category = request.GET.get('category')
    exclude_ids = request.GET.get('exclude_ids', '')
    limit = int(request.GET.get('limit', 20))
    
    queryset = ActionImage.objects.filter(
        is_active=True,
        difficulty=difficulty
    )
    
    if category:
        queryset = queryset.filter(category=category)
    
    if exclude_ids:
        try:
            exclude_list = [int(x.strip()) for x in exclude_ids.split(',') if x.strip()]
            queryset = queryset.exclude(id__in=exclude_list)
        except ValueError:
            pass  # Invalid exclude_ids format, ignore
    
    # Randomize selection
    images = list(queryset)
    random.shuffle(images)
    
    serializer = ActionImageSerializer(images[:limit], many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_next_action_image(request):
    """
    Intelligently select next action based on child's learning profile
    Uses adaptive algorithm to prioritize struggling actions and introduce new ones
    """
    child_id = request.GET.get('child_id')
    session_id = request.GET.get('session_id')
    
    if not child_id or not session_id:
        return Response(
            {'error': 'child_id and session_id are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        child = Child.objects.get(id=child_id, user=request.user)
        session = ActionActivitySession.objects.get(id=session_id, child=child)
        
        # Get or create profile
        profile, _ = ChildActionProfile.objects.get_or_create(
            child=child,
            defaults={'current_difficulty_level': 1}
        )
        
        # Get already shown actions in this session
        shown_ids = list(session.attempts.values_list('action_image_id', flat=True))
        
        # Select next action using adaptive algorithm
        next_action = select_adaptive_action(profile, session.difficulty_level, shown_ids)
        
        if next_action:
            serializer = ActionImageSerializer(next_action)
            return Response(serializer.data)
        else:
            return Response(
                {'error': 'No more actions available at this difficulty level'},
                status=status.HTTP_404_NOT_FOUND
            )
    
    except (Child.DoesNotExist, ActionActivitySession.DoesNotExist):
        return Response(
            {'error': 'Invalid child or session'},
            status=status.HTTP_404_NOT_FOUND
        )


# ============================================
# SESSION MANAGEMENT ENDPOINTS
# ============================================

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def start_action_session(request):
    """
    Initialize a new action identification session
    Creates session with appropriate difficulty level based on child's profile
    """
    child_id = request.data.get('child_id')
    preferred_mode = request.data.get('preferred_input_mode', 'touch')
    
    try:
        child = Child.objects.get(id=child_id, user=request.user)
        
        # Get or create profile
        profile, created = ChildActionProfile.objects.get_or_create(
            child=child,
            defaults={
                'current_difficulty_level': 1,
                'preferred_input_mode': preferred_mode
            }
        )
        
        # Update preferred mode if provided
        if preferred_mode and preferred_mode != profile.preferred_input_mode:
            profile.preferred_input_mode = preferred_mode
            profile.save()
        
        # Create new session
        session = ActionActivitySession.objects.create(
            child=child,
            difficulty_level=profile.current_difficulty_level,
            preferred_input_mode=profile.preferred_input_mode
        )
        
        serializer = ActionActivitySessionSerializer(session)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
        
    except Child.DoesNotExist:
        return Response(
            {'error': 'Child not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_action_attempt(request):
    """
    Record and evaluate an action identification attempt
    Handles all input methods: touch, voice, caregiver-assisted
    """
    serializer = ActionAttemptCreateSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    session_id = serializer.validated_data['session_id']
    action_image_id = serializer.validated_data['action_image_id']
    child_response = serializer.validated_data['child_response'].strip().lower()
    input_method = serializer.validated_data['input_method']
    response_time = serializer.validated_data.get('response_time_seconds')
    
    try:
        session = ActionActivitySession.objects.get(id=session_id)
        
        # Verify session belongs to user's child
        if session.child.user != request.user:
            return Response(
                {'error': 'Unauthorized access'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        action_image = ActionImage.objects.get(id=action_image_id)
        
        # Evaluate answer
        correct_answers = action_image.get_all_correct_answers()
        is_correct, confidence = evaluate_response(
            child_response, 
            correct_answers,
            input_method
        )
        
        # Create attempt record
        attempt = ActionAttempt.objects.create(
            session=session,
            action_image=action_image,
            child_response=child_response,
            is_correct=is_correct,
            response_time_seconds=response_time,
            input_method_used=input_method,
            confidence_score=confidence if input_method == 'voice' else None
        )
        
        # Update session statistics
        session.total_attempts += 1
        if is_correct:
            session.correct_answers += 1
            session.stars_earned += 1
        session.save()
        
        # Update child profile
        update_child_action_profile(session.child, action_image, is_correct)
        
        # Generate feedback
        feedback_message = generate_feedback_message(is_correct, action_image)
        
        return Response({
            'attempt_id': attempt.id,
            'is_correct': is_correct,
            'correct_answer': action_image.action_name,
            'stars_earned': 1 if is_correct else 0,
            'confidence_score': confidence,
            'feedback_message': feedback_message,
            'session_stats': {
                'total_attempts': session.total_attempts,
                'correct_answers': session.correct_answers,
                'accuracy_rate': session.accuracy_rate
            }
        })
        
    except (ActionActivitySession.DoesNotExist, ActionImage.DoesNotExist):
        return Response(
            {'error': 'Invalid session or action image'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def complete_action_session(request):
    """
    Finalize a session and award stars to progress system
    Updates child's adaptive profile based on performance
    """
    serializer = ActionSessionCompleteSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    session_id = serializer.validated_data['session_id']
    
    try:
        session = ActionActivitySession.objects.get(id=session_id)
        
        # Verify session belongs to user's child
        if session.child.user != request.user:
            return Response(
                {'error': 'Unauthorized access'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Mark session as complete
        session.completed_at = timezone.now()
        session.save()
        
        # Create progress entry for general tracking
        ProgressEntry.objects.create(
            child=session.child,
            module='autism',
            activity_id=f'action-identification-{session.id}',
            success=session.accuracy_rate >= 70,
            stars_earned=session.stars_earned,
            notes=f'Completed {session.total_attempts} attempts with {session.accuracy_rate:.1f}% accuracy'
        )
        
        # Award stars
        star_balance, _ = StarBalance.objects.get_or_create(
            child=session.child,
            defaults={'total_stars': 0, 'available_stars': 0}
        )
        star_balance.total_stars += session.stars_earned
        star_balance.available_stars += session.stars_earned
        star_balance.save()
        
        # Update child profile
        profile = session.child.action_profile
        profile.total_sessions += 1
        profile.total_attempts += session.total_attempts
        profile.total_correct += session.correct_answers
        profile.last_activity = timezone.now()
        
        # Calculate and update average session duration
        if session.duration_minutes:
            total_duration = profile.average_session_duration * (profile.total_sessions - 1)
            profile.average_session_duration = (
                (total_duration + session.duration_minutes) / profile.total_sessions
            )
        
        profile.save()
        
        # Adaptive difficulty adjustment
        difficulty_changed = adjust_difficulty_level(profile, session)
        
        return Response({
            'session_complete': True,
            'total_stars_earned': session.stars_earned,
            'accuracy_rate': session.accuracy_rate,
            'duration_minutes': session.duration_minutes,
            'next_difficulty_level': profile.current_difficulty_level,
            'difficulty_changed': difficulty_changed,
            'total_sessions': profile.total_sessions,
            'overall_accuracy': profile.overall_accuracy
        })
        
    except ActionActivitySession.DoesNotExist:
        return Response(
            {'error': 'Session not found'},
            status=status.HTTP_404_NOT_FOUND
        )


# ============================================
# PROFILE & ANALYTICS ENDPOINTS
# ============================================

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_child_action_profile(request, child_id):
    """
    Retrieve adaptive learning profile for a child
    Includes recent sessions and progress analytics
    """
    try:
        child = Child.objects.get(id=child_id, user=request.user)
        
        # Get or create profile
        profile, _ = ChildActionProfile.objects.get_or_create(
            child=child,
            defaults={'current_difficulty_level': 1}
        )
        
        # Get recent sessions
        recent_sessions = ActionActivitySession.objects.filter(
            child=child,
            completed_at__isnull=False
        ).order_by('-completed_at')[:5]
        
        # Calculate progress metrics
        metrics = calculate_progress_metrics(child)
        
        serializer = ChildActionProfileSerializer(profile)
        session_serializer = ActionActivitySessionSerializer(recent_sessions, many=True)
        
        return Response({
            'profile': serializer.data,
            'recent_sessions': session_serializer.data,
            'metrics': metrics
        })
        
    except Child.DoesNotExist:
        return Response(
            {'error': 'Child not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_action_analytics(request, child_id):
    """
    Get detailed analytics for action identification progress
    """
    try:
        child = Child.objects.get(id=child_id, user=request.user)
        days = int(request.GET.get('days', 30))
        
        analytics = generate_detailed_analytics(child, days)
        
        return Response(analytics)
        
    except Child.DoesNotExist:
        return Response(
            {'error': 'Child not found'},
            status=status.HTTP_404_NOT_FOUND
        )


# ============================================
# HELPER FUNCTIONS
# ============================================

def select_adaptive_action(profile, difficulty_level, exclude_ids):
    """
    Intelligently select next action based on learning profile
    Priority: 40% struggling, 40% new, 20% review mastered
    """
    struggling_ids = [int(x) for x in (profile.struggling_actions or [])]
    mastered_ids = [int(x) for x in (profile.mastered_actions or [])]
    
    # Weighted random selection
    selection_type = random.choices(
        ['struggling', 'new', 'review'],
        weights=[40, 40, 20]
    )[0]
    
    # Try to get action based on selection type
    if selection_type == 'struggling' and struggling_ids:
        action = ActionImage.objects.filter(
            id__in=struggling_ids,
            difficulty=difficulty_level,
            is_active=True
        ).exclude(id__in=exclude_ids).order_by('?').first()
        
        if action:
            return action
    
    if selection_type == 'new':
        action = ActionImage.objects.filter(
            difficulty=difficulty_level,
            is_active=True
        ).exclude(
            id__in=mastered_ids + struggling_ids + exclude_ids
        ).order_by('?').first()
        
        if action:
            return action
    
    if selection_type == 'review' and mastered_ids:
        action = ActionImage.objects.filter(
            id__in=mastered_ids,
            difficulty=difficulty_level,
            is_active=True
        ).exclude(id__in=exclude_ids).order_by('?').first()
        
        if action:
            return action
    
    # Fallback: any available action at appropriate difficulty
    return ActionImage.objects.filter(
        difficulty=difficulty_level,
        is_active=True
    ).exclude(id__in=exclude_ids).order_by('?').first()


def evaluate_response(child_response, correct_answers, input_method):
    """
    Evaluate child's response with fuzzy matching for voice input
    Returns (is_correct, confidence_score)
    """
    # Direct match
    if child_response in correct_answers:
        return True, 1.0
    
    # For voice input, use fuzzy matching
    if input_method == 'voice':
        from difflib import SequenceMatcher
        
        max_similarity = 0
        for correct in correct_answers:
            similarity = SequenceMatcher(None, child_response, correct).ratio()
            max_similarity = max(max_similarity, similarity)
        
        # Accept if similarity > 0.75 (75% match)
        if max_similarity >= 0.75:
            return True, max_similarity
        
        return False, max_similarity
    
    return False, 0.0


def generate_feedback_message(is_correct, action_image):
    """
    Generate autism-friendly feedback messages
    Calm, positive, and encouraging
    """
    if is_correct:
        messages = [
            f"🌟 Great job! That's {action_image.action_name}!",
            f"✨ Perfect! You found {action_image.action_name}!",
            f"🎉 Excellent! Yes, that's {action_image.action_name}!",
            f"👍 Wonderful! {action_image.action_name} is correct!",
        ]
        return random.choice(messages)
    else:
        return f"Let's try again. This is {action_image.action_name}."


def update_child_action_profile(child, action_image, is_correct):
    """
    Update adaptive learning profile based on performance
    Tracks mastery and struggling actions
    """
    profile, _ = ChildActionProfile.objects.get_or_create(child=child)
    
    action_id = str(action_image.id)
    
    # Update streak
    profile.update_streak(is_correct)
    
    if is_correct:
        # Check if action should be marked as mastered
        recent_attempts = ActionAttempt.objects.filter(
            session__child=child,
            action_image=action_image
        ).order_by('-timestamp')[:3]
        
        # Master if last 3 attempts were correct
        if (len(recent_attempts) == 3 and 
            all(attempt.is_correct for attempt in recent_attempts)):
            profile.add_mastered_action(action_id)
    else:
        # Check if action should be marked as struggling
        recent_attempts = ActionAttempt.objects.filter(
            session__child=child,
            action_image=action_image
        ).order_by('-timestamp')[:3]
        
        incorrect_count = sum(1 for attempt in recent_attempts if not attempt.is_correct)
        
        # Mark as struggling if 2+ of last 3 attempts were incorrect
        if incorrect_count >= 2:
            profile.add_struggling_action(action_id)


def adjust_difficulty_level(profile, session):
    """
    Adaptive difficulty adjustment based on performance
    Returns True if difficulty was changed
    """
    accuracy = session.accuracy_rate
    attempts = session.total_attempts
    
    # Need minimum attempts to make a decision
    if attempts < 5:
        return False
    
    old_level = profile.current_difficulty_level
    
    # Promote to next level if consistently performing well
    if accuracy >= 85 and attempts >= 10:
        if profile.current_difficulty_level < 4:
            profile.current_difficulty_level += 1
            profile.save()
            return True
    
    # Drop to easier level if struggling significantly
    elif accuracy < 50 and attempts >= 10:
        if profile.current_difficulty_level > 1:
            profile.current_difficulty_level -= 1
            profile.save()
            return True
    
    return False


def calculate_progress_metrics(child):
    """
    Calculate comprehensive progress metrics
    """
    # Get all completed sessions
    sessions = ActionActivitySession.objects.filter(
        child=child,
        completed_at__isnull=False
    )
    
    if not sessions.exists():
        return {
            'total_sessions': 0,
            'average_accuracy': 0,
            'improvement_trend': 0,
            'actions_mastered': 0,
            'actions_struggling': 0
        }
    
    # Calculate metrics
    total_sessions = sessions.count()
    avg_accuracy = sessions.aggregate(Avg('correct_answers'))['correct_answers__avg'] or 0
    
    # Calculate improvement trend (last 5 vs previous 5)
    recent_sessions = list(sessions.order_by('-completed_at')[:10])
    if len(recent_sessions) >= 10:
        recent_5_accuracy = sum(s.accuracy_rate for s in recent_sessions[:5]) / 5
        previous_5_accuracy = sum(s.accuracy_rate for s in recent_sessions[5:10]) / 5
        improvement_trend = recent_5_accuracy - previous_5_accuracy
    else:
        improvement_trend = 0
    
    # Get profile stats
    profile = child.action_profile
    
    return {
        'total_sessions': total_sessions,
        'average_accuracy': round(avg_accuracy, 2),
        'improvement_trend': round(improvement_trend, 2),
        'actions_mastered': profile.mastered_count,
        'actions_struggling': profile.struggling_count,
        'longest_streak': profile.longest_streak,
        'current_streak': profile.current_streak
    }


def generate_detailed_analytics(child, days):
    """
    Generate comprehensive analytics report
    """
    from datetime import timedelta
    
    end_date = timezone.now()
    start_date = end_date - timedelta(days=days)
    
    sessions = ActionActivitySession.objects.filter(
        child=child,
        started_at__gte=start_date,
        completed_at__isnull=False
    ).order_by('started_at')
    
    if not sessions.exists():
        return {
            'period_days': days,
            'no_data': True
        }
    
    # Daily performance trend
    daily_trend = []
    for session in sessions:
        daily_trend.append({
            'date': session.started_at.date().isoformat(),
            'accuracy': session.accuracy_rate,
            'stars_earned': session.stars_earned
        })
    
    # Most challenging actions
    difficult_actions = ActionAttempt.objects.filter(
        session__child=child,
        session__started_at__gte=start_date,
        is_correct=False
    ).values(
        'action_image__action_name'
    ).annotate(
        error_count=Count('id')
    ).order_by('-error_count')[:5]
    
    # Input method preferences
    input_methods = ActionAttempt.objects.filter(
        session__child=child,
        session__started_at__gte=start_date
    ).values('input_method_used').annotate(
        count=Count('id'),
        accuracy=Avg('is_correct') * 100
    )
    
    profile = child.action_profile
    
    return {
        'period_days': days,
        'total_sessions': sessions.count(),
        'total_attempts': sum(s.total_attempts for s in sessions),
        'overall_accuracy': round(
            sum(s.correct_answers for s in sessions) / sum(s.total_attempts for s in sessions) * 100, 2
        ) if sum(s.total_attempts for s in sessions) > 0 else 0,
        'total_stars_earned': sum(s.stars_earned for s in sessions),
        'daily_trend': daily_trend,
        'challenging_actions': list(difficult_actions),
        'input_method_stats': list(input_methods),
        'current_difficulty': profile.current_difficulty_level,
        'mastered_actions_count': profile.mastered_count,
        'struggling_actions_count': profile.struggling_count,
        'longest_streak': profile.longest_streak
    }