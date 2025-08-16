from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Unite, Chapter, EnrollmentRequest
from .forms import  ChapterForm, SubjectForm,  EnrollmentRequestForm
from django.contrib import messages
from django.http import HttpResponse
from .decorators import teacher_required


@login_required
def subject_list(request):
    if request.user.is_student:
        enrollment = EnrollmentRequest.objects.filter (student = request.user, status = EnrollmentRequest.PENDING)
        subjects = Unite.objects.filter(enrollmentrequest__student=request.user, enrollmentrequest__status=EnrollmentRequest.APPROVED).distinct()
    if request.user.is_teacher: 
        subjects = Unite.objects.filter(created_by=request.user)
    elif (request.user.is_superuser and request.user.is_student) or (request.user.is_superuser and request.user.is_teacher):
        subjects = Unite.objects.all()
    return render(request, 'lecon/subject_list.html', {'subjects': subjects, 'enrollment': enrollment})

@login_required
def subject_detail(request, pk):
    subject = get_object_or_404(Unite, pk=pk)
    chapters = subject.chapters.all().order_by('order')
    mcq_quizzes = subject.mcq_quizzes.all()
    qa_quizzes = subject.qa_quizzes.all()
    context = {
        'subject': subject,
        'chapters': chapters,
        'mcq_quizzes': mcq_quizzes,
        'qa_quizzes': qa_quizzes,
    }
    return render(request, 'lecon/subject_detail.html', context)

@login_required
def chapter_detail(request, subject_pk, chapter_pk):
    unite = Unite.objects.get(id=subject_pk)
    chapter = get_object_or_404(Chapter, pk=chapter_pk, ue__pk=subject_pk)
    mcqs = chapter.mcq_set.all()
    qas = chapter.questionanswer_set.all()
    lessons = chapter.copy_set.all()
    document = chapter.importer_set.all()
    tfs = chapter.truefalsequiz_set.all()
    context = {
        'unite': unite,
        'chapter': chapter,
        'mcqs': mcqs,
        'qas': qas,
        'lessons': lessons,
        'document': document,
        'tfs': tfs,
    }

    return render(request, 'lecon/chapter_detail.html', context)

@login_required
def create_subject(request):
    if not (request.user.is_teacher or request.user.is_superuser or request.user.is_staff) :
        return redirect('utilisateur:dashboard')
    
    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            subject = form.save(commit=False)
            subject.created_by = request.user
            subject.save()
            messages.success(request, 'Subject created successfully!')
            return redirect('lecon:subject_list')
    else:
        form = SubjectForm()
    return render(request, 'lecon/subject_form.html', {'form': form})

@login_required
@teacher_required
def create_chapter(request, unite_id):
    if request.user.is_superuser:
        unite = get_object_or_404(Unite, id=unite_id)
    else:
        unite = get_object_or_404(Unite, id=unite_id, created_by=request.user)
    if request.method == 'POST':
        form = ChapterForm(request.POST)
        if form.is_valid():
            chapter = form.save(commit=False)
            chapter.ue = unite  # Set the Unite from URL
            # chapter.prof = request.user.get_full_name() or request.user.username
            chapter.save()
            return redirect('lecon:subject_detail', pk=unite.id)
    else:
        # Pre-fill the form with default order
        last_chapter = Chapter.objects.filter(ue=unite).order_by('-order').first()
        initial_order = last_chapter.order + 1 if last_chapter else 1
        
        form = ChapterForm(initial={
            'order': initial_order,
            'is_active': True
        })
    
    return render(request, 'lecon/chapter_form.html', {
        'form': form,
        'unite': unite
    })

@login_required
def subject_detail(request, pk):
    unite = get_object_or_404(Unite, pk=pk)
    
    context = {
        'unite': unite,
        'chapters': unite.chapters.all().order_by('order')
    }
    return render(request, 'lecon/subject_detail.html', context)


@login_required
def enrollment_request(request):
    if request.method == 'POST':
        form = EnrollmentRequestForm(request.POST, user=request.user)
        if form.is_valid():
            form.save()
            return redirect('lecon:subject_list')
    else:
        form = EnrollmentRequestForm(user=request.user)
    
    context = {
        'form': form,
    }
    return render(request, 'lecon/enrollment_request.html', context)