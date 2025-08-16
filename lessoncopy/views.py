from django.views.generic import UpdateView
from django.urls import reverse_lazy
from django.core.exceptions import PermissionDenied
from lecon.decorators import teacher_required
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render 
from django.urls import reverse
from lecon.models import Chapter, Unite
from .forms import CopyForm, DocumentUploadForm
from .models import Copy
from .utils import extract_docx_to_model, prepare_table_data, extract_pptx_to_model, extract_pdf_to_model
from django.contrib import messages
from docx import Document
from pptx import Presentation
import fitz  # PyMuPDF
import os

@login_required
@teacher_required
def copy_create(request, chapter_id):
    chapter = get_object_or_404(Chapter, id=chapter_id)
    
    # Verify ownership
    if not request.user.is_superuser and chapter.ue.created_by != request.user:
        raise PermissionDenied

    if request.method == 'POST':
        form = CopyForm(request.POST, request.FILES, chapter=chapter, user=request.user)
        if form.is_valid():
            copy = form.save(commit=False)
            copy.chapter = chapter
            copy.save()
            return redirect('lecon:chapter_detail', unite_pk=chapter.ue.id, chapter_pk=chapter.id)
    else:
        form = CopyForm(chapter=chapter, user=request.user)

    return render(request, 'lessoncopy/copy_form.html', {
        'form': form,
        'chapter': chapter,
        'is_superuser': request.user.is_superuser
    })


@login_required
def copy_view(request, unite_id, chapter_id):
    unite = Unite.objects.get(id = unite_id)
    chapter = Chapter.objects.get(id = chapter_id)
    copies = chapter.copy_set.all()
    def tableur():
        for copie in copies:
            table = copie.table
            return table
    table_data = prepare_table_data(tableur(), header=True)

    # CREATE THE DIRECTORY IF ?OT EXISTED
    lesson_path = f"../../../documents/{unite.level}/{unite.semester}/{unite.title}"
    if not os.path.exists (lesson_path):
        os.makedirs (lesson_path)

    # GENERATIGN A WORD DOCUMENT
    doc = Document()
    doc.add_paragraph(f"Fait le : {chapter.created_at}")
    doc.add_paragraph (f"Mis à jour le : {chapter.updated_at}")
    doc.add_heading(chapter.title, 0)
    if chapter.prof != "":
        doc.add_paragraph (chapter.prof)

    # assigning the contenus as variable and setting an attribute to access each field
    for cont in copies:
        setattr (request, "heading_level", cont.heading_level)
        setattr(request, "heading", cont.heading)
        setattr(request, "content", cont.content)
        setattr(request, "image", cont.image)
        setattr(request, "caption", cont.caption)
        setattr(request, "table", cont.table)

        match cont.heading_level.lower():
            case '1':
                doc.add_heading (cont.heading, 1)
            case '2':
                doc.add_heading (cont.heading, 2)
            case '3':
                doc.add_heading (cont.heading, 3)
            case '4':
                doc.add_heading (cont.heading, 4)
            case '5':
                doc.add_heading (cont.heading, 5)
            case '6':
                doc.add_heading (cont.heading, 6)
            case '7':
                doc.add_heading (cont.heading, 7)
            case '7':
                doc.add_heading (cont.heading, 7)
            case '8':
                doc.add_heading (cont.heading, 8)
            case '9':
                doc.add_heading (cont.heading, 9)
            case _:
                print ('no style')

        if cont.content is not None:
            doc.add_paragraph (cont.content)
        if cont.explanation is not None:
            doc.add_paragraph (f"Explication : {cont.explanation}")
        if cont.image != "":
            doc.add_picture (cont.image)
        if cont.caption is not None:
            doc.add_paragraph (cont.caption)
        # if cont.table is not None:
        #     doc.add_table (cont.table)
                
    doc.save (f"{lesson_path}/{chapter.title}.docx")      
    # doc.save(f"../../{unite.level}/{unite.semester}/{unite.title}/{chapter.title}.docx")

    context = {
        "chapter": chapter,
        "copies": copies,
        "unite": unite,
        "table_data": table_data,
    }

    return render(request, "lessoncopy/lesson.html", context)


@teacher_required
@login_required
def modify_copy(request, chapter_id, copy_id):
    chapter = Chapter.objects.get (id = chapter_id)
    copy = Copy.objects.get (id = copy_id, chapter = chapter_id)
    if request.method == 'POST':
        form = CopyForm (request.POST, request.FILES, instance=copy)
        if form.is_valid():
            form.save()
            messages.success (request, 'The modifcations saved succeffuly!')
            return redirect ('lessoncopy:lesson', chapter.ue.id, chapter.id)
    else:
        form = CopyForm (instance = copy)
    
    return render (request, 'lessoncopy/modify_copy_form.html', {'chapter': chapter, 'copy': copy, 'form': form})

@teacher_required
@login_required
def delete_copy(request, chapter_id, copy_id):
    chapter = get_object_or_404(Chapter, id=chapter_id)
    copy = get_object_or_404(Copy, id=copy_id, chapter_id=chapter_id)

    if request.method == 'POST':  # confirm before deleting
        copy.delete()
        messages.success(request, 'The copy was deleted successfully!')
        return redirect('lessoncopy:lesson', chapter.ue.id, chapter.id)



class CopyUpdateView(UpdateView):
    model = Copy
    form_class = CopyForm
    template_name = 'lessoncopy/edit.html'
    
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['chapter'] = self.object.chapter
        kwargs['user'] = self.request.user
        return kwargs
    
    def get_success_url(self):
        # Get the chapter from the Copy instance
        chapter = self.object.chapter
        
        # Verify the chapter and its related Unite exist
        if not chapter or not chapter.ue:
            raise ValueError("Associated chapter or Unite not found")
        
        return reverse('lecon:chapter_detail', kwargs={
            'subject_pk': chapter.ue.id,
            'chapter_pk': chapter.id
        })
    
    def dispatch(self, request, *args, **kwargs):
        obj = self.get_object()
        if not request.user.is_superuser and obj.chapter.ue.created_by != request.user:
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)


def upload_document(request, chapter_id):
    chapter = Chapter.objects.get(id = chapter_id)
    if request.method == 'POST':
        form = DocumentUploadForm(request.POST, request.FILES)
        if form.is_valid():
            uploaded_file = form.save(commit=False)
            uploaded_file.chapter = chapter
            ext = os.path.splitext(uploaded_file.file.name)[1].lower()
            if ext == '.docx':
                uploaded_file.file_type = 'docx'
            elif ext == '.pdf':
                uploaded_file.file_type = 'pdf'
            elif ext == '.pptx':
                uploaded_file.file_type = 'pptx'
            else:
                form.add_error('file', 'Unsupported file type')
                return render(request, 'upload.html', {'form': form})
            uploaded_file.save()
            file_obj = uploaded_file.file
            file_obj.open('rb')
            if uploaded_file.file_type == 'docx':
                extracted = extract_docx_to_model(file_obj.path, chapter_id)
                messages.success(request, 'Word document imported successfully!')
            elif uploaded_file.file_type == 'pdf':
                extracted = extract_pdf_to_model(file_obj.path, chapter_id)
                messages.success(request, 'PPTX document imported successfully!')
            elif uploaded_file.file_type == 'pptx':
                extracted = extract_pptx_to_model(file_obj.path, chapter_id)
                messages.success(request, 'PDF document imported successfully!')
            file_obj.close()
            # for item in extracted:
            #     Copy.objects.create(
            #         document=uploaded_file,
            #         heading=item.get('heading'),
            #         body=item['body']
            #     )
            return redirect('lecon:chapter_detail', chapter.ue.id, chapter.id)
    else:
        form = DocumentUploadForm()
    return render(request, 'lessoncopy/upload.html', {'form': form, 'chapter': chapter})


