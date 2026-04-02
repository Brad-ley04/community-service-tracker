from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Report

def report_view(request):
    """View for reporting a new issue"""
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        category = request.POST.get('category')
        location = request.POST.get('location')
        measurements = request.POST.get('measurements')
        technical_notes = request.POST.get('technical_notes')
        
        if not title or not description or not category or not location:
            messages.error(request, 'Please fill in all required fields')
            return redirect('report')
        
        report = Report.objects.create(
            user=request.user if request.user.is_authenticated else None,
            title=title,
            description=description,
            category=category,
            location=location,
            status='pending',
            measurements=measurements,
            technical_notes=technical_notes
        )
        
        if 'photo' in request.FILES:
            report.photo = request.FILES['photo']
            report.save()
        
        messages.success(request, f'Report submitted! Reference ID: #{report.id}. Similar issues in your area typically addressed within 3-5 days.')
        return redirect('dashboard')
    
    return render(request, 'reports/report.html')


def dashboard_view(request):
    """View showing user's reported issues"""
    if request.user.is_authenticated:
        user_reports = Report.objects.filter(user=request.user).order_by('-created_at')
    else:
        user_reports = Report.objects.none()
    
    # Add location history count to each report
    for report in user_reports:
        report.location_history_count = Report.objects.filter(
            location__icontains=report.location.split(',')[0] if ',' in report.location else report.location,
            id__lt=report.id
        ).count()
        report.location_history = Report.objects.filter(
            location__icontains=report.location.split(',')[0] if ',' in report.location else report.location,
            id__lt=report.id
        ).order_by('-created_at')[:5]
    
    context = {
        'reports': user_reports,
        'pending_count': user_reports.filter(status='pending').count(),
        'in_progress_count': user_reports.filter(status='in_progress').count(),
        'resolved_count': user_reports.filter(status='resolved').count(),
        'total_reports': user_reports.count(),
    }
    
    return render(request, 'reports/dashboard.html', context)


def report_detail_view(request, report_id):
    """View for seeing a single report details"""
    report = get_object_or_404(Report, id=report_id)
    
    # Get location history
    location_history = Report.objects.filter(
        location__icontains=report.location.split(',')[0] if ',' in report.location else report.location,
        id__lt=report.id
    ).order_by('-created_at')[:5]
    
    context = {
        'report': report,
        'location_history': location_history,
    }
    return render(request, 'reports/detail.html', context)


def verify_report(request, report_id):
    """View for verifying a resolved report"""
    report = get_object_or_404(Report, id=report_id)
    
    if request.method == 'POST':
        rating = request.POST.get('rating')
        verification_photo = request.FILES.get('verification_photo')
        
        report.verified = True
        report.verification_rating = rating
        if verification_photo:
            report.verification_photo = verification_photo
        report.save()
        
        messages.success(request, f'Thank you for verifying report #{report.id}! Your feedback helps improve community services.')
        return redirect('dashboard')
    
    return render(request, 'reports/verify.html', {'report': report})