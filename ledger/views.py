from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Sum, Count, Avg, Max, Q
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import DetailView
from .forms import EntryForm, Filters
from .models import Entry


def mine(request):
    return Entry.objects.filter(owner=request.user).select_related('category')


def totals(rows):
    data = rows.aggregate(
        income=Sum('amount', filter=Q(kind='in'), default=0),
        spent=Sum('amount', filter=Q(kind='out'), default=0),
        average=Avg('amount', filter=Q(kind='out'), default=0),
        largest=Max('amount', filter=Q(kind='out'), default=0),
        count=Count('pk'))
    data['balance'] = data['income'] - data['spent']
    return data


def home(request):
    if not request.user.is_authenticated:
        return render(request, 'welcome.html')
    rows = mine(request)
    return render(request, 'dashboard.html', {'rows':rows[:6], **totals(rows)})


def register(request):
    form = UserCreationForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.save())
        return redirect('home')
    return render(request, 'form.html', {'form':form, 'title':'Регистрация'})


@login_required
def profile(request):
    return render(request, 'profile.html', totals(mine(request)))


def filtered(request):
    form = Filters(request.GET)
    rows = mine(request)
    if not form.is_valid():
        return form, rows.none()
    data = form.cleaned_data
    for field, lookup in [('q','title__icontains'), ('kind','kind'), ('category','category'),
                          ('since','date__gte'), ('until','date__lte')]:
        if data[field]:
            rows = rows.filter(**{lookup:data[field]})
    return form, rows.order_by(data['sort'] or '-date', '-pk')


@login_required
def entries(request):
    form, rows = filtered(request)
    return render(request,'entries.html', {'form':form, 'rows':rows})


@login_required
def stats(request):
    form, rows = filtered(request)
    groups = rows.values('category__name','kind').annotate(
        total=Sum('amount'), number=Count('pk')).order_by('-total')
    return render(request,'stats.html', {'form':form, 'groups':groups, **totals(rows)})


class Detail(LoginRequiredMixin, DetailView):
    template_name = 'detail.html'

    def get_queryset(self):
        return mine(self.request)


@login_required
def edit(request, pk=None):
    entry = get_object_or_404(mine(request), pk=pk) if pk else Entry(owner=request.user)
    form = EntryForm(request.POST if request.method == 'POST' else None, instance=entry)
    if request.method == 'POST' and form.is_valid():
        return redirect('detail', pk=form.save().pk)
    return render(request,'form.html', {'form':form, 'title':'Редактирование' if pk else 'Новая операция'})


@login_required
def delete(request, pk):
    entry = get_object_or_404(mine(request), pk=pk)
    if request.method == 'POST':
        entry.delete()
        return redirect('entries')
    return render(request,'delete.html', {'object':entry})
