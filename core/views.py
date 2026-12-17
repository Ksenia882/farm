from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render

from .forms import RecordForm
from .models import Record

SECTIONS = dict(Record.Section.choices)


def section_title(section):
    if section not in SECTIONS:
        raise Http404("Раздел не найден")
    return SECTIONS[section]


@login_required
def home(request):
    records = Record.objects.filter(owner=request.user)
    cards = [
        {"key": key, "title": title, "count": records.filter(section=key).count()}
        for key, title in SECTIONS.items()
    ]
    return render(request, "core/home.html", {"cards": cards})


@login_required
def listing(request, section):
    title = section_title(section)
    records = Record.objects.filter(owner=request.user, section=section)
    return render(request, "core/list.html", {
        "title": title, "section": section, "records": records,
    })


@login_required
def edit(request, section, pk=None):
    title = section_title(section)
    if pk is None:
        record = Record(owner=request.user, section=section)
    else:
        record = get_object_or_404(Record, pk=pk, owner=request.user, section=section)
    form = RecordForm(request.POST if request.method == "POST" else None, instance=record)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("listing", section=section)
    return render(request, "core/form.html", {
        "form": form, "title": title, "editing": pk is not None, "section": section,
    })


@login_required
def delete(request, pk):
    record = get_object_or_404(Record, pk=pk, owner=request.user)
    if request.method == "POST":
        section = record.section
        record.delete()
        return redirect("listing", section=section)
    return render(request, "core/delete.html", {"record": record})
