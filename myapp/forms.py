# myapp/forms.py

from django import forms
from .models import Supply

class SupplySelectionForm(forms.Form):
    def __init__(self, *args, **kwargs):
        supplies = kwargs.pop('supplies')
        super().__init__(*args, **kwargs)
        for supply in supplies:
            self.fields[f'supply_{supply.id}'] = forms.IntegerField(
                label=f"{supply.name} (Unit price: ${supply.unit_price})",
                min_value=0,
                required=False,
                initial=0,
                widget=forms.NumberInput(attrs={'class': 'quantity-input'})
            )
