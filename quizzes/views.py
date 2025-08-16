from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.http import JsonResponse
from .models import MCQQuiz, QAQuiz, MCQAttempt, QAAttempt, StudentAnswer,MCQ, QuestionAnswer, MCQResult, QAAnswer, QAResult, TrueFalseQuiz, TrueFalseResult
from .forms import MCQForm, QAForm, MCQQuizForm, QAQuizForm, CSVUploadForm
from .utils import calculate_similarity #, compare_texts
from lecon.models import Chapter, Unite
from django.contrib import messages
import csv
from io import TextIOWrapper


# MCQ
@login_required
def start_mcq(request, chapter_id):
    chapter = get_object_or_404(Chapter, pk=chapter_id)
    questions = chapter.mcq_set.all().order_by('?')[:10] # Random question by 10
    
    return render(request, 'quizzes/mcq.html', {'chapter': chapter, 'questions': questions})

@login_required
def submit_mcq(request, chapter_id):
    chapter = Chapter.objects.get(id=chapter_id)
    questions = chapter.mcq_set.all()
    if request.method == 'POST':
        # total = 0
        correct = 0

        for question in questions:
            selected_option = request.POST.get(f'question_{question.id}')
            if selected_option and int(selected_option) == question.correct_option:
                correct += 1
            # total += 1
        
        # score = (correct / total) * 100 if total > 0 else 0
        score = (correct / 10) * 100
        context = {
            'score': score,
            'questions': questions,
            'user': request.user,
            'chapter': chapter,
            # 'total': total,
            'correct': correct,
        }
        MCQResult.objects.create (user=request.user, chapter=chapter, score=score)
        
        return render(request, 'quizzes/mcq_result.html', context)
    
    return redirect('lecon:chapter_detail', chapter.ue.id, chapter.id)


# MCQ QUIZ
@login_required
def start_mcq_quiz(request, quiz_id):
    quiz = get_object_or_404(MCQQuiz, pk=quiz_id)
    
    # Check if user has attempts left
    attempts = MCQAttempt.objects.filter(quiz=quiz, student=request.user).count()
    if attempts >= quiz.max_attempts:
        return render(request, 'quizzes/no_attempts_left.html', {'quiz': quiz})
    
    # Check if quiz is available
    now = timezone.now()
    if now < quiz.start_date or now > quiz.end_date:
        return render(request, 'quizzes/quiz_not_available.html', {'quiz': quiz})
    
    # Create new attempt
    attempt = MCQAttempt.objects.create(
        quiz=quiz,
        student=request.user,
        score=0,
        completed=False
    )
    
    return render(request, 'quizzes/mcq_quiz.html', {
        'quiz': quiz,
        'attempt': attempt,
        'questions': quiz.questions.all().order_by('?')[:10]  # Random 10 questions
    })

@login_required
def submit_mcq_quiz(request, attempt_id):
    if request.method == 'POST':
        attempt = get_object_or_404(MCQAttempt, pk=attempt_id, student=request.user)
        
        # Calculate score
        correct = 0
        total = 0
        for question in attempt.quiz.questions.all():
            selected_option = request.POST.get(f'question_{question.id}')
            if selected_option and int(selected_option) == question.correct_option:
                correct += 1
            total += 1
        
        score = (correct / total) * 100 if total > 0 else 0
        
        # Update attempt
        attempt.score = score
        attempt.completed = True
        attempt.end_time = timezone.now()
        attempt.save()
        
        return render(request, 'quizzes/quiz_result.html', {
            'score': score,
            'correct': correct,
            'total': total,
            'quiz': attempt.quiz
        })
    
    return redirect('utilisateur:dashboard')


# QA
@login_required
def start_qa(request, chapter_id):
    chapter = get_object_or_404(Chapter, id=chapter_id)
    questions = chapter.questionanswer_set.all().order_by('?')[:10]

    if questions is None:
        return render (request, '404.html')
    
    return render(request, 'quizzes/qa.html', {'chapter': chapter, 'questions': questions,})

@login_required
def submit_qa(request, chapter_id):
    chapter = get_object_or_404 (Chapter, id = chapter_id)
    questions = chapter.questionanswer_set.all()
    answers = {}
    total_similarity = 0
    # questions_count = 0

    if request.method == 'POST':
        # Process each question
        for question in questions:
            answer = request.POST.get(f'question_{question.id}', '').strip()
            answers[str(question.id)] = answer  # Store answer (even if empty)
            
            if answer:  # Only process non-empty answers
                try:
                    similarity = calculate_similarity(answer, question.sample_answer)
                    # similarity = compare_texts(answer, question.sample_answer)
                    total_similarity += similarity
                    # questions_count += 1
                    
                    QAAnswer.objects.create(
                        chapter = chapter,
                        question=question,
                        answer=answer,
                        student = request.user,
                    )

                except Exception as e:
                    print(f"Error processing answer for question {question.id}: {e}")
        
        # Calculate average score
        # avg_similarity = (total_similarity / questions_count) if questions_count > 0 else 0
        avg_similarity = (total_similarity / 10)
        
        QAResult.objects.create(
                        chapter = chapter,
                        student = request.user,
                        score = avg_similarity,
                    )
       
        return render(request, 'quizzes/qa_chapter_result.html', {
            'score': avg_similarity,
            # 'answered_questions': questions_count,
            'chapter': chapter, 
            'questions': questions,
            'score': avg_similarity,
        })
    
    return redirect('lecon:subject_detail', chapter.ue.id)


# QA QUIZ
@login_required
def start_qa_quiz(request, quiz_id):
    quiz = get_object_or_404(QAQuiz, pk=quiz_id)

    if quiz is None:
        return render (request, '404.html')

    # Check attempts
    attempts = QAAttempt.objects.filter(quiz=quiz, student=request.user).count()
    if attempts >= quiz.max_attempts:
        return render(request, 'quizzes/no_attempts_left.html', {'quiz': quiz})
    
    # Check availability
    now = timezone.now()
    if now < quiz.start_date or now > quiz.end_date:
        return render(request, 'quizzes/quiz_not_available.html', {'quiz': quiz})
    
    # Create new attempt
    attempt = QAAttempt.objects.create(
        quiz=quiz,
        student=request.user,
        completed=False
    )
    
    return render(request, 'quizzes/qa_quiz.html', {
        'quiz': quiz,
        'attempt': attempt,
        'questions': quiz.questions.all()
    })

@login_required
def submit_qa_quiz(request, attempt_id):
    if request.method == 'POST':
        attempt = get_object_or_404(QAAttempt, pk=attempt_id, student=request.user)
        answers = {}
        total_similarity = 0
        questions_count = 0
        
        # Process each question
        for question in attempt.quiz.questions.all():
            answer = request.POST.get(f'question_{question.id}', '').strip()
            answers[str(question.id)] = answer  # Store answer (even if empty)
            
            if answer:  # Only process non-empty answers
                try:
                    similarity = calculate_similarity(answer, question.sample_answer)
                    # similarity = compare_texts(answer, question.sample_answer)
                    total_similarity += similarity
                    questions_count += 1
                    
                    StudentAnswer.objects.create(
                        attempt=attempt,
                        question=question,
                        answer=answer,
                        similarity_score=similarity
                    )
                except Exception as e:
                    print(f"Error processing answer for question {question.id}: {e}")
        
        # Calculate average score
        avg_similarity = (total_similarity / questions_count) if questions_count > 0 else 0
        
        # Update attempt
        attempt.score = avg_similarity
        attempt.similarity_score = avg_similarity
        attempt.completed = True
        attempt.end_time = timezone.now()
        attempt.answers = answers
        attempt.save()
        
        return render(request, 'quizzes/qa_result.html', {
            'score': avg_similarity,
            'attempt': attempt,
            'total_questions': attempt.quiz.questions.count(),
            'answered_questions': questions_count
        })
    
    return redirect('utilisateur:dashboard')


# CREATE
@login_required
def create_mcq(request, chapter_pk):
    chapter = get_object_or_404(Chapter, pk=chapter_pk)
    
    # Permission check - superuser or teacher who owns the Unite
    if not (request.user.is_superuser or 
        (request.user.is_teacher and chapter.ue.created_by == request.user)):
        messages.error(request, "You don't have permission to create MCQs for this chapter.")
        return redirect('utilisateur:dashboard')
    
    if request.method == 'POST':
        form = MCQForm(request.POST)
        if form.is_valid():
            mcq = form.save(commit=False)
            mcq.chapter = chapter
            mcq.created_by = request.user
            mcq.save()
            messages.success(request, 'MCQ added successfully!')
            return redirect('lecon:chapter_detail', subject_pk=chapter.ue.pk, chapter_pk=chapter.pk)
    else:
        form = MCQForm()
    
    return render(request, 'quizzes/mcq_form.html', {
        'form': form,
        'chapter': chapter,
        'is_superuser': request.user.is_superuser
    })

@login_required
def create_qa(request, chapter_pk):
    chapter = get_object_or_404(Chapter, pk=chapter_pk)
    
    # Permission check - superuser or teacher who owns the Unite
    if not (request.user.is_superuser or 
           (request.user.is_teacher and chapter.ue.created_by == request.user)):
        messages.error(request, "You don't have permission to create Q&A for this chapter.")
        return redirect('utilisateur:dashboard')
    
    if request.method == 'POST':
        form = QAForm(request.POST)
        if form.is_valid():
            qa = form.save(commit=False)
            qa.chapter = chapter
            qa.created_by = request.user
            qa.save()
            messages.success(request, 'Question & Answer added successfully!')
            return redirect('lecon:chapter_detail', subject_pk=chapter.ue.pk, chapter_pk=chapter.pk)
    else:
        form = QAForm()
    
    return render(request, 'quizzes/qa_form.html', {
        'form': form,
        'chapter': chapter,
        'is_superuser': request.user.is_superuser
    })

@login_required
def create_mcq_quiz(request, subject_pk):
    if request.user.is_superuser:
        subject = get_object_or_404(Unite, id=subject_pk)
        messages.warning(request, 'You are creating a quiz as admin')
    elif request.user.is_teacher:    
        subject = get_object_or_404(Unite, id=subject_pk, created_by=request.user)
    else:
        messages.error(request, "Only teachers and admin can create quizzes")
        return redirect('utilisateur:dashboard')
    
    if request.method == 'POST':
        form = MCQQuizForm(request.POST, user=request.user)
        if form.is_valid():
            quiz = form.save(commit=False)
            quiz.subject = subject
            quiz.save()
            form.save_m2m()
            messages.success(request, 'MCQ Quiz created successfully!')
            return redirect('lecon:subject_detail', pk=subject.pk)
    else:
        form = MCQQuizForm(user=request.user)
        # Set initial chapters from this subject
        form.fields['chapters'].queryset = subject.chapters.all()
    
    return render(request, 'quizzes/mcq_quiz_form.html', {
        'form': form,
        'subject': subject
    })

@login_required
def create_qa_quiz(request, subject_pk):
    if request.user.is_superuser:
        subject = get_object_or_404(Unite, id=subject_pk)
        messages.warning(request, 'You are creating a quiz as admin')
    elif request.user.is_teacher:    
        subject = get_object_or_404(Unite, id=subject_pk, created_by=request.user)
    else:
        messages.error(request, "Only teachers and admin can create quizzes")
        return redirect('utilisateur:dashboard')
    
    if request.method == 'POST':
        form = QAQuizForm(request.POST, user=request.user)
        if form.is_valid():
            quiz = form.save(commit=False)
            quiz.subject = subject
            quiz.save()
            form.save_m2m()
            messages.success(request, 'QA Quiz created successfully!')
            return redirect('lecon:subject_detail', pk=subject.pk)
    else:
        form = QAQuizForm(user=request.user)
        # Set initial chapters from this subject
        form.fields['chapters'].queryset = subject.chapters.all()
    
    return render(request, 'quizzes/qa_quiz_form.html', {
        'form': form,
        'subject': subject
    })

@login_required
def upload_csv_mcq(request, chapter_id):
    chapter = Chapter.objects.get(id = chapter_id)
    user = request.user
    if request.method == 'POST':
        form = CSVUploadForm(request.POST, request.FILES)
        if form.is_valid():
            csv_file = request.FILES['csv_file']
            
            if not csv_file.name.endswith('.csv'):
                messages.error(request, 'Please upload a CSV file')
                return redirect('quizzes:upload_csv_mcq', chapter_id)
            
            try:
                file_data = TextIOWrapper(csv_file.file, encoding='utf-8')
                csv_reader = csv.DictReader(file_data)
                
                
                for row_num, row in enumerate(csv_reader, 1):
                    try:
                        MCQ.objects.create(
                            chapter = chapter,
                            created_by = user,
                            question = row.get('question'),
                            option1 = row.get('option1'),
                            option2 = row.get('option2'),
                            option3 = row.get('option3'),
                            option4 = row.get('option4'),
                            correct_option = row.get('correct'),
                            time_limit = 30,
                        )
                    except Exception as e:
                        messages.warning(request, f'Error in row {row_num}: {str(e)}')
                        continue
                
                messages.success(request, 'CSV data imported successfully!')
                return redirect('lecon:chapter_detail', chapter.ue.id, chapter.id)
            
            except Exception as e:
                messages.error(request, f'Error processing CSV: {str(e)}')
                return redirect('quizzes:upload_csv_mcq', chapter_id)
    else:
        form = CSVUploadForm()
    
    return render(request, 'quizzes/upload_csv_mcq.html', {'form': form, 'chapter': chapter})

@login_required
def upload_csv_qa(request, chapter_id):
    chapter = Chapter.objects.get(id = chapter_id)
    user = request.user
    if request.method == 'POST':
        form = CSVUploadForm(request.POST, request.FILES)
        if form.is_valid():
            csv_file = request.FILES['csv_file']
            
            if not csv_file.name.endswith('.csv'):
                messages.error(request, 'Please upload a CSV file')
                return redirect('quizzes:upload_csv_qa', chapter_id)
            
            try:
                file_data = TextIOWrapper(csv_file.file, encoding='utf-8')
                csv_reader = csv.DictReader(file_data)
                
                
                for row_num, row in enumerate(csv_reader, 1):
                    try:
                        QuestionAnswer.objects.create(
                            chapter = chapter,
                            created_by = user,
                            question = row.get('question'),
                            sample_answer = row.get('answer'),
                            time_limit = 30,
                        )
                    except Exception as e:
                        messages.warning(request, f'Error in row {row_num}: {str(e)}')
                        continue
                
                messages.success(request, 'CSV data imported successfully!')
                return redirect('lecon:chapter_detail', chapter.ue.id, chapter.id)
            
            except Exception as e:
                messages.error(request, f'Error processing CSV: {str(e)}')
                return redirect('quizzes:upload_csv_qa', chapter_id)
    else:
        form = CSVUploadForm()
    
    return render(request, 'quizzes/upload_csv_qa.html', {'form': form, 'chapter': chapter})


# TRUE OR FALSE 
@login_required
def upload_csv_tf (request, chapter_id):
    chapter = get_object_or_404 (Chapter, id=chapter_id)
    user = request.user 
    if request.method == 'POST':
        form = CSVUploadForm(request.POST, request.FILES)
        if form.is_valid():
            csv_file = request.FILES['csv_file']
            
            if not csv_file.name.endswith('.csv'):
                messages.error(request, 'Please upload a CSV file')
                return redirect('quizzes:upload_csv_tf', chapter_id)
            
            try:
                file_data = TextIOWrapper(csv_file.file, encoding='utf-8')
                csv_reader = csv.DictReader(file_data)
                
                
                for row_num, row in enumerate(csv_reader, 1):
                    try:
                        TrueFalseQuiz.objects.create(
                            chapter = chapter,
                            created_by = user,
                            question = row.get('question'),
                            answer = row.get('answer'),
                            time_limit = 30,
                        )
                    except Exception as e:
                        messages.warning(request, f'Error in row {row_num}: {str(e)}')
                        continue
                
                messages.success(request, 'CSV data imported successfully!')
                return redirect('lecon:chapter_detail', chapter.ue.id, chapter.id)
            
            except Exception as e:
                messages.error(request, f'Error processing CSV: {str(e)}')
                return redirect('quizzes:upload_csv_qa', chapter_id)
    else:
        form = CSVUploadForm()
    
    return render(request, 'quizzes/upload_csv_tf.html', {'form': form, 'chapter': chapter})

@login_required
def start_tf (request, chapter_id):
    chapter = get_object_or_404 (Chapter, id=chapter_id)
    questions = chapter.truefalsequiz_set.all().order_by('?')[:10]
    student = request.user
    if request.method == 'POST':
        score = 0
        for question in questions :
            user_answer = request.POST.get(f'question_{question.id}')=='True'
            if user_answer == question.answer:
                score += 1
        total = score * 10 # score in percent (100/10)
        correct = score
        context = {
            'chapter': chapter,
            'questions': questions,
            'student': student,
            'score': total,
            'correct': correct,
        }
        if student.is_authenticated:
            TrueFalseResult.objects.create(
                chapter=chapter,
                student = student,
                score = total
            )
        return render (request, 'quizzes/tf_result.html', context)

    return render (request, 'quizzes/start_tf.html', {'chapter': chapter, 'questions':questions})


# RESULTS
@login_required
def mcq_results(request):
    if (request.user.is_superuser and request.user.is_student) or (request.user.is_superuser and request.user.is_teacher):
        mcq_results = MCQResult.objects.all()
    else:
        mcq_results = MCQResult.objects.filter(user=request.user)
    
    return render(request, 'quizzes/mcq_results.html', {
        'mcq_results': mcq_results,
    })

@login_required
def tf_results (request):
    if request.user.is_superuser or request.user.is_teacher :
        tf_results = TrueFalseResult.objects.all().order_by('-created_at')
    else:
        tf_results = TrueFalseResult.objects.filter(student = request.user)
    
    return render (request, 'quizzes/tf_results.html', {'tf_results': tf_results})

@login_required
def qa_results (request):
    if request.user.is_superuser or request.user.is_teacher :
        qa_results = QAResult.objects.all().order_by('-created_at')
    else:
        qa_results = QAResult.objects.filter(student = request.user)
    
    return render (request, 'quizzes/tf_results.html', {'qa_results': qa_results})

@login_required
def mcq_quiz_results(request):
    if (request.user.is_superuser and request.user.is_student) or (request.user.is_superuser and request.user.is_teacher):
        mcq_quizzes = MCQQuiz.objects.all()
    if request.user.is_teacher:
        mcq_quizzes = MCQQuiz.objects.filter(subject__created_by=request.user)
    else:
        mcq_quizzes = MCQQuiz.objects.filter(subject__students=request.user) 
    
    return render(request, 'quizzes/mcq_quiz_results.html', {
        'mcq_quizzes': mcq_quizzes,
    })

@login_required
def qa_quiz_results(request):
    if (request.user.is_superuser and request.user.is_student) or (request.user.is_superuser and request.user.is_teacher):
        qa_quizzes = QAQuiz.objects.all()      
    if request.user.is_teacher:
        qa_quizzes = QAQuiz.objects.filter(subject__created_by=request.user)
    else:
        qa_quizzes = QAQuiz.objects.filter(subject__students=request.user)
    
    return render(request, 'quizzes/qa_quiz_results.html', {
        'qa_quizzes': qa_quizzes
    })
