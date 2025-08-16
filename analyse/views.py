from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import StudySession, PerformanceAnalytics
from django.db.models import Sum, Avg, Count
from datetime import datetime, timedelta


@login_required
def study_analytics(request):
    # Last 30 days data
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30)
    
    # Get all study sessions for the user in the last 30 days
    sessions = StudySession.objects.filter(
        student=request.user,
        start_time__gte=start_date
    ).select_related('subject', 'chapter').order_by('start_time')
    
    # Calculate total study time per subject (with 0 default)
    subject_stats = sessions.values('subject__title').annotate(
        total_time=Sum('duration') or 0,  # Ensure never None
        session_count=Count('id'),
        avg_duration=Avg('duration') or 0  # Ensure never None
    )
    
    # Calculate daily study time (with 0 default)
    daily_stats = sessions.extra(
        select={'date': "date(start_time)"}
    ).values('date').annotate(
        total_time=Sum('duration') or 0,  # Ensure never None
        session_count=Count('id')
    ).order_by('date')
    
    # Calculate overall totals with proper defaults
    total_study_minutes = sessions.aggregate(total=Sum('duration'))['total'] or 0
    total_study_hours = round(total_study_minutes / 60, 1) if total_study_minutes else 0
    average_daily_study = round(total_study_minutes / 30, 1) if total_study_minutes else 0
    
    context = {
        'subject_stats': subject_stats,
        'daily_stats': daily_stats,
        'total_study_minutes': total_study_minutes,
        'total_study_hours': total_study_hours,  # Pre-calculated hours
        'average_daily_study': average_daily_study,
        'sessions': sessions
    }
    def minutes_to_hours(minutes):
        try:
            return round(float(minutes) / 60, 1)
        except (TypeError, ValueError):
            return 0
    
    context['total_study_hours'] = minutes_to_hours(total_study_minutes)
    
    return render(request, 'analyse/study_analytics.html', context)


@login_required
def performance_analytics(request):
    analytics = PerformanceAnalytics.objects.filter(student=request.user).order_by('-date')
    return render(request, 'analyse/performance_analytics.html', {'analytics': analytics})