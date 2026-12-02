from django.db.models import QuerySet
from django.core.paginator import Paginator
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, render, redirect

from accounts.models import Profile
from .forms import PropertyFilterForm, PropertyForm, DealRequestForm
from .models import Property, DealRequest



def property_list(request: HttpRequest) -> HttpResponse:
    properties: QuerySet[Property] = Property.objects.all()
    form = PropertyFilterForm(request.GET)

    if form.is_valid():
        data = form.cleaned_data
        if data['q']:
            properties = properties.filter(title__icontains=data['q'])
        if data['city']:
            properties = properties.filter(city=data['city'])
        if data['deal_type']:
            properties = properties.filter(deal_type=data['deal_type'])
    else:
        properties = properties.none()

    page_obj = Paginator(properties, 2).get_page(request.GET.get('page'))

    return render(
        request,
        'properties/property_list.html',
        context={'form': form, 'object_list': page_obj.object_list, 'page_obj': page_obj},

    )


def property_detail(request: HttpRequest, pk: int) -> HttpResponse:
    property: Property = get_object_or_404(Property, pk=pk)
    return render(request, 'properties/property_detail.html', context={'object': property})


@login_required
def my_properties(request: HttpRequest) -> HttpResponse:
    properties: QuerySet[Property] = Property.objects.filter(owner=request.user)
    return render(request, 'properties/my_properties.html', context={'objects_list': properties})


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


@login_required
def property_edit(request: HttpRequest, pk: int) -> HttpResponse:
    property: Property = get_object_or_404(Property, pk=pk, owner=request.user)
    form = PropertyForm(request.POST or None, request.FILES or None, instance=property)

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect(property)

    return render(request, 'properties/property_form.html', context={'form': form, 'object': property})


@login_required
def property_delete(request: HttpRequest, pk: int) -> HttpResponse:
    property: Property = get_object_or_404(Property, pk=pk, owner=request.user)
    if request.method == 'POST':
        property.delete()
        redirect('properties:mine')
    return render(request, 'properties/property_confirm_delete.html', context={'object': property})


@login_required
def deal_request_create(request: HttpRequest, property_pk: int) -> HttpResponse:
    property: Property = get_object_or_404(Property, pk=property_pk)
    if not Profile.objects.filter(user=request.user, role=Profile.SEEKER).exists():
        return HttpResponseForbidden('Отправлять заявки может только соискатель')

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
        'properties/deal_request_from.html',
        context={'form': form, 'property': property}
    )