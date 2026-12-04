from django.db.models import QuerySet
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.http import HttpRequest, HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, UpdateView, DeleteView

from accounts.models import Profile
from .forms import PropertyFilterForm, PropertyForm, DealRequestForm
from .models import Property, DealRequest


class PropertyListView(ListView):
    model = Property
    template_name = 'properties/property_list.html'
    paginate_by = 2

    def get_queryset(self):
        properties = super().get_queryset()
        self.filter_form = PropertyFilterForm(self.request.GET)
        if not self.filter_form.is_valid():
            return properties.none()

        data = self.filter_form.cleaned_data
        if data['q']:
            properties = properties.filter(title__icontains=data['q'])
        if data['city']:
            properties = properties.filter(city=data['city'])
        if data['deal_type']:
            properties = properties.filter(deal_type=data['deal_type'])
        return properties

    def paginate_queryset(self, queryset, page_size):
        paginator = self.get_paginator(queryset, page_size)
        page = paginator.get_page(self.request.GET.get(self.page_kwarg))
        return paginator, page, page.object_list, page.has_other_pages()

    def get_context_data(
        self, *, object_list = ..., **kwargs
    ):
        return super().get_context_data(form=self.filter_form, **kwargs)


class PropertyDetailView(DetailView):
    model = Property
    template_name = 'properties/property_detail.html'


class OwnedPropertyMixin(LoginRequiredMixin):
    model = Property

    def get_queryset(self):
        return super().get_queryset().filter(owner=self.request.user)

class MyPropertiesView(OwnedPropertyMixin, ListView):
    template_name = 'properties/my_properties.html'


@login_required
def property_create(request: HttpRequest) -> HttpResponse:
    if not Profile.objects.filter(user=request.user, role=Profile.OWNER).exists():
        return HttpResponseForbidden('Добавлять объекты недвижимости может только владелец')

    form = PropertyForm(request.POST or None, request.FILES or None)

    if request.method == 'POST' and form.is_valid():
        property = form.save(commit=False)
        property.owner = request.user
        property.save()
        return redirect(property)

    return render(request, 'properties/property_form.html', context={'form': form})


class PropertyUpdateView(OwnedPropertyMixin, UpdateView):
    form_class = PropertyForm
    template_name = 'properties/property_form.html'
    http_method_names = ['get', 'post', 'head', 'options']


class PropertyDeleteView(OwnedPropertyMixin, DeleteView):
    template_name = 'properties/property_confirm_delete.html'
    success_url = reverse_lazy('properties:mine')
    http_method_names = ['get', 'post', 'head', 'options']


@login_required
def deal_request_create(request: HttpRequest, pk: int) -> HttpResponse:
    property: Property = get_object_or_404(Property, pk=pk)
    if not Profile.objects.filter(user=request.user, role=Profile.SEEKER).exists():
        messages.warning(request, 'Отправлять заявки может только соискатель')
        return redirect(property.get_absolute_url())

    form = DealRequestForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        deal_request: DealRequest = form.save(commit=False)
        deal_request.property = property
        deal_request.applicant = request.user
        deal_request.save()
        messages.success(request, 'Заявка отправлена. С вами свяжутся по указанному телефону')
        return redirect(property)

    return render(
        request,
        'properties/deal_request_form.html',
        context={'form': form, 'property': property}
    )