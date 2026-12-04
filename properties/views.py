from django.db.models import QuerySet
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.http import HttpRequest, HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, UpdateView, DeleteView, CreateView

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


class PropertyCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = Property
    form_class = PropertyForm
    template_name = 'properties/property_form.html'
    permission_denied_message = 'Добавлять объекты недвижимости может только владелец'

    def test_func(self):
        return Profile.objects.filter(
            user=self.request.user,
            role=Profile.OWNER,
        ).exists()

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class PropertyUpdateView(OwnedPropertyMixin, UpdateView):
    form_class = PropertyForm
    template_name = 'properties/property_form.html'
    http_method_names = ['get', 'post', 'head', 'options']


class PropertyDeleteView(OwnedPropertyMixin, DeleteView):
    template_name = 'properties/property_confirm_delete.html'
    success_url = reverse_lazy('properties:mine')
    http_method_names = ['get', 'post', 'head', 'options']


class DealRequestCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    model = DealRequest
    form_class = DealRequestForm
    template_name = 'properties/deal_request_form.html'

    def setup(self, request, *args, **kwargs):
        super().setup(request, *args, **kwargs)
        self.property = get_object_or_404(Property, pk=self.kwargs['pk'])

    def test_func(self):
        return Profile.objects.filter(
            user=self.request.user,
            role=Profile.SEEKER,
        ).exists()

    def handle_no_permission(self):
        if not self.request.user.is_authenticated:
            return super().handle_no_permission()
        messages.warning(self.request, 'Отправлять заявки может только соискатель')
        return redirect(self.property)

    def get_context_data(self, **kwargs):
        return super().get_context_data(property=self.property, **kwargs)

    def form_valid(self, form):
        form.instance.property = self.property
        form.instance.applicant = self.request.user
        messages.success(
            self.request,
            'Заявка отправлена. С вами свяжутся по указанному телефону',
        )
        return super().form_valid(form)

    def get_success_url(self):
        return self.property.get_absolute_url()
    