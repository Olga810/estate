from django import forms

from .models import Property, DealRequest


class PropertyFilterForm(forms.Form):
    q = forms.CharField(label='Название', required=False, max_length=100)
    city = forms.CharField(label='Город', required=False, max_length=100)
    deal_type = forms.ChoiceField(
        label='Тип сделки', required=False,
        choices= [('', 'Любая')] + Property.DEAL_CHOICES
    )


class PropertyForm(forms.ModelForm):
    class Meta:
        model = Property
        fields = [
            'title', 'description', 'property_type', 'deal_type',
            'city', 'address', 'rooms', 'area', 'price', 'photo',
        ]
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}


class DealRequestForm(forms.ModelForm):
    class Meta:
        model = DealRequest
        fields = ['phone', 'message']
        widgets = {'message': forms.Textarea(attrs={'rows': 4})}